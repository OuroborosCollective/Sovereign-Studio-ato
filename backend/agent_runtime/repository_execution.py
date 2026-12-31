"""Single-Agent repository execution through Sovereign's internal executor.

Sovereign owns the persisted job, repository checkout, workspace mutation,
evidence closeout and Draft-PR gates. No external execution worker is used.
"""

from __future__ import annotations

import asyncio
import hashlib
import logging
import os
from pathlib import Path
import re
import threading
import time
from typing import Any, Callable, Final
import uuid

from .contracts import SovereignAgentEvent, sanitize_agent_text
from .cognitive_repository_tools import BoundRepositoryToolset, create_repository_single_agent_task
from .cognitive_run_store import (
    append_repository_executor_heartbeat,
    create_agent_run,
    read_agent_run,
    read_agent_task_ids,
    record_agent_stage_event,
    transition_agent_run,
)
from .cognitive_swarm_agents import MissionIntent, SwarmExecutionError, run_free_single_agent, run_paid_single_agent
from .cognitive_usage_billing import AgentBillingError, AgentStageBilling
from .draft_pr_gate import draft_pr_input_from_job, prepare_draft_pr
from .durable_workflow import (
    PermissionDecision,
    StepKind,
    WorkflowBinding,
    WorkflowDefinition,
    WorkflowStep,
    approve_permission,
    canonical_sha256,
    create_permission_request,
)
from .durable_workflow_store import (
    append_permission_receipt,
    bind_repository_job_permission,
    persist_workflow_run,
    read_latest_permission_receipt,
    read_permission_authority_head,
    read_repository_job_permission_binding,
)
from .revocation_closure import RevocationClosureError, require_live_permission
from .rescue import resolve_github_head
from .evidence_gate import EvidenceGateInput, evaluate_agent_evidence
from .git_workspace import git_diff_check, git_diff_full
from .job_lifecycle import create_sovereign_agent_job, generate_agent_job_id
from .repository_miha_hunt import (
    MihaCodeHuntError, run_repository_miha_code_hunt, persist_repository_miha_code_hunt,
)
from .job_store import (
    StoredSovereignAgentJob,
    append_agent_event,
    compare_and_swap_agent_job_external_ref,
    list_reconcilable_repository_jobs,
    stored_job_from_row,
    mark_draft_pr_prepared,
    read_agent_job,
    update_agent_job_state,
)
from .tool_runner import run_agent_job_tool
from .workspace_policy import repo_dir_for_workspace, validate_workspace_relative_path, workspace_root as configured_workspace_root
from .workspace_capacity import admit_workspace_operation, WorkspaceCapacityError
from llm_execution_resolver import (
    FREE_SINGLE_AGENT_PROFILE,
    FREE_SWARM_PROFILE,
    PAID_SWARM_PROFILE,
    advance_free_revolver_resolution,
    load_execution_resolution,
)
from llm_revolver import route_quota_scope
from llm_transport import route_provider_model


ConnectionFactory = Callable[[], Any]

_REPOSITORY_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_EXECUTOR_PREFIX: Final[str] = "sovereign-local-runner:"
_EXECUTOR_RETRY_PREFIX: Final[str] = "sovereign-local-runner:retry:"
_EXECUTOR_PENDING_PREFIX: Final[str] = "sovereign-local-runner:pending:submit:"
_EXECUTOR_CLAIM_PREFIX: Final[str] = "sovereign-local-runner:claim:"
_MAX_FREE_ROUTE_ATTEMPTS: Final[int] = 3
_MAX_CLOSEOUT_DIFF_BYTES: Final[int] = 2_000_000
_MAX_CLOSEOUT_CHANGED_FILES: Final[int] = 50
_MAX_DOCUMENTATION_REGRESSION_BYTES: Final[int] = 1_000_000
_DOCUMENTATION_SUFFIXES: Final[frozenset[str]] = frozenset({".md", ".mdx", ".rst"})
_DOCUMENTATION_ROOT_FILES: Final[frozenset[str]] = frozenset({
    "README.md", "CONTRIBUTING.md", "SECURITY.md", "CODE_OF_CONDUCT.md",
    "AGENTS.md", "AGENTS_SKILLS.md", "AGENTS_BEST_PRACTICES.md", "AGENTS_KNOWLEDGE.md", "Memory.md",
})

_ALLOWED_REGRESSION_PREFIXES: Final[tuple[tuple[str, ...], ...]] = (
    ("python", "-m", "pytest"),
    ("python3", "-m", "pytest"),
    ("pytest",),
    ("pnpm", "test"),
    ("pnpm", "run", "test"),
    ("pnpm", "run", "type-check"),
    ("pnpm", "run", "test:all"),
    ("pnpm", "exec", "vitest", "run"),
    ("npm", "test"),
    ("npm", "run", "test"),
    ("npm", "run", "type-check"),
    ("npm", "run", "test:all"),
    ("npx", "vitest", "run"),
    ("npx", "jest"),
    ("go", "test"),
    ("cargo", "test"),
)
_SHELL_CONTROL_TOKENS: Final[frozenset[str]] = frozenset({"||", ";", "|", ">", ">>", "<", "<<", "&"})
_RECONCILER_THREAD_LOCK = threading.Lock()
_RECONCILER_THREAD: threading.Thread | None = None
_LOGGER = logging.getLogger(__name__)
REPOSITORY_EXECUTION_MODE: Final[str] = "free"


def repository_execution_manifest() -> dict[str, Any]:
    """Declare the same bounded policy enforced at submit, never worker liveness."""
    return {
        "executor": "sovereign-local-runner", "agentMode": "single",
        "executionModes": [REPOSITORY_EXECUTION_MODE, "paid"], "draftPrOnly": True,
        "freeToPaidFallbackAllowed": False, "paidBilling": "agents-sdk-stage-reservation-and-settlement",
    }


class RepositoryExecutionError(RuntimeError):
    """Fail-closed persisted repository execution error."""


class RepositoryExecutionTransientError(RepositoryExecutionError):
    """A readback failed but no executor side effect may be repeated."""


def _bounded_env_seconds(name: str, default: float, minimum: float, maximum: float) -> float:
    try:
        value = float(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        value = default
    return max(minimum, min(value, maximum))


def _repository_reconciler_poll_seconds() -> float:
    return _bounded_env_seconds("SOVEREIGN_REPOSITORY_RECONCILER_POLL_SECONDS", 2.0, 0.5, 30.0)


def _executor_heartbeat_seconds() -> float:
    return _bounded_env_seconds("SOVEREIGN_REPOSITORY_HEARTBEAT_SECONDS", 15.0, 5.0, 60.0)


def _record_repository_free_route_cooldown(
    get_connection: ConnectionFactory,
    *,
    resolution: Any,
    failure: SwarmExecutionError,
) -> None:
    """Cool down one rejected FreeLLM quota scope before advancing the revolver."""
    try:
        route = dict(resolution.primary_route)
        scope = route_quota_scope(route)
    except (AttributeError, TypeError, ValueError):
        return
    cooldown_seconds = 60 if failure.http_status == 429 else 300
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """INSERT INTO llm_route_revolver_state
                       (quota_scope, status, consecutive_failures, cooldown_until,
                        quota_remaining, quota_reset_at, last_route_id,
                        last_http_status, last_blocker, last_attempt_at, updated_at)
                   VALUES (%s, 'cooldown', 1,
                           NOW() + (%s * INTERVAL '1 second'),
                           0, NOW() + (%s * INTERVAL '1 second'),
                           %s, %s, %s, NOW(), NOW())
                   ON CONFLICT (quota_scope) DO UPDATE SET
                       status='cooldown',
                       consecutive_failures=llm_route_revolver_state.consecutive_failures + 1,
                       cooldown_until=EXCLUDED.cooldown_until,
                       quota_remaining=0,
                       quota_reset_at=EXCLUDED.quota_reset_at,
                       last_route_id=EXCLUDED.last_route_id,
                       last_http_status=EXCLUDED.last_http_status,
                       last_blocker=EXCLUDED.last_blocker,
                       last_attempt_at=NOW(),
                       updated_at=NOW()""",
                (
                    scope,
                    cooldown_seconds,
                    cooldown_seconds,
                    str(route.get("id") or "")[:240],
                    failure.http_status,
                    failure.family[:240],
                ),
            )
        connection.commit()
    except Exception:
        rollback = getattr(connection, "rollback", None)
        if callable(rollback):
            rollback()
    finally:
        close = getattr(connection, "close", None)
        if callable(close):
            close()


async def _run_with_executor_heartbeat(
    invocation: Callable[[], Any], *, get_connection: ConnectionFactory,
    job: StoredSovereignAgentJob, run_id: str, claim_ref: str,
    deadline: float | None = None,
) -> Any:
    def observe() -> bool:
        heartbeat_conn = get_connection()
        try:
            return append_repository_executor_heartbeat(
                heartbeat_conn, user_id=job.user_id, job_id=job.job_id,
                run_id=run_id, claim_ref=claim_ref,
            )
        finally:
            _close_reconciler_connection(heartbeat_conn)

    if not observe():
        raise RepositoryExecutionError("EXECUTOR_HEARTBEAT_CLAIM_NOT_CURRENT")

    async def heartbeat() -> None:
        while True:
            await asyncio.sleep(_executor_heartbeat_seconds())
            try:
                if not observe():
                    return
            except Exception as exc:
                _LOGGER.warning("repository heartbeat unavailable job=%s type=%s", job.job_id, type(exc).__name__)

    observer = asyncio.create_task(heartbeat())
    try:
        if deadline is None:
            return await invocation()
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise RepositoryExecutionError("FREE_REPOSITORY_DEADLINE_EXCEEDED")
        try:
            return await asyncio.wait_for(invocation(), timeout=remaining)
        except asyncio.TimeoutError as exc:
            raise RepositoryExecutionError("FREE_REPOSITORY_TIMEOUT: automatic replay stopped.") from exc
    finally:
        observer.cancel()
        try:
            await observer
        except asyncio.CancelledError:
            pass


def _configured_repository_url() -> str:
    value = os.getenv(
        "SOVEREIGN_CONTROLLER_REPOSITORY",
        "OuroborosCollective/Sovereign-Studio-ato",
    ).strip()
    if not _REPOSITORY_PATTERN.fullmatch(value):
        raise RepositoryExecutionError("SOVEREIGN_CONTROLLER_REPOSITORY is invalid")
    return f"https://github.com/{value}"


def _resolve_expected_head_sha(repo_url: str, branch: str) -> str:
    """Resolve a branch HEAD SHA via the public GitHub API (read-only)."""
    try:
        revision = resolve_github_head(repo_url, branch, token=None)
    except (ValueError, OSError) as exc:
        raise RepositoryExecutionError(
            "repository head could not be resolved for "
            f"{repo_url}#{branch}: {sanitize_agent_text(str(exc), 200)}"
        ) from exc
    sha = str(revision.get("baseSha") or "").strip().lower()
    if not sha:
        raise RepositoryExecutionError(
            f"repository head resolved an empty SHA for {repo_url}#{branch}"
        )
    return sha


def _normalized_repository_payload(body: dict[str, Any]) -> dict[str, Any]:
    mode = str(body.get("mode") or "free").strip().lower()
    agent_mode = str(body.get("agentMode") or "single").strip().lower()
    intent_mode = str(body.get("intentMode") or "repository_execution").strip().lower()
    if mode not in repository_execution_manifest()["executionModes"]:
        raise RepositoryExecutionError("repository execution requires explicit mode=free or mode=paid; paid fallback is forbidden")
    if agent_mode != "single":
        raise RepositoryExecutionError("repository execution requires exactly one agent")
    if intent_mode != "repository_execution":
        raise RepositoryExecutionError("repository execution requires intentMode=repository_execution")
    if body.get("allowAutoMerge") is True:
        raise RepositoryExecutionError("repository execution may not auto-merge")

    mission = str(body.get("mission") or "").strip()
    if not mission:
        raise RepositoryExecutionError("repository execution mission is required")
    repo_url = str(body.get("repositoryUrl") or body.get("repoUrl") or _configured_repository_url()).strip()
    branch = str(body.get("repositoryBranch") or body.get("branch") or "main").strip() or "main"
    payload: dict[str, Any] = {
        "repoUrl": repo_url,
        "branch": branch,
        "mission": mission,
        "draftPrOnly": True,
        "allowAutoMerge": False,
    }
    if mode == "paid":
        payload["executionMode"] = "paid"
    expected_head = str(body.get("expectedHeadSha") or "").strip().lower()
    if expected_head:
        payload["expectedHeadSha"] = expected_head
    return payload


def _claim(kind: str, identity: str = "") -> str:
    digest = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:16] if identity else "new"
    return f"{_EXECUTOR_CLAIM_PREFIX}{kind}:{digest}:{uuid.uuid4().hex}"


def _executor_ref(job_id: str, retry: bool = False) -> str:
    return f"{_EXECUTOR_RETRY_PREFIX if retry else _EXECUTOR_PREFIX}{job_id}"


def _pending_submit_ref(job_id: str) -> str:
    digest = hashlib.sha256(job_id.encode("utf-8")).hexdigest()[:24]
    return f"{_EXECUTOR_PENDING_PREFIX}{digest}"


def is_repository_executor_job(job: StoredSovereignAgentJob | None) -> bool:
    return bool(job and str(job.external_ref or "").startswith(_EXECUTOR_PREFIX))


def _synchronize_linked_agent_run_blocked(
    conn: Any,
    *,
    job: StoredSovereignAgentJob,
    blocker: str,
    stage: str,
    next_action: str = "REPAIR_REPOSITORY_EXECUTION_BLOCKER",
) -> None:
    """Keep persisted Agents-SDK run/task state aligned with a blocked repository job."""

    run_id = f"repo-{job.job_id}"
    try:
        run = read_agent_run(conn, user_id=job.user_id, run_id=run_id)
        if run is None:
            return
        if str(getattr(run, "status", "") or "").upper() in {
            "BLOCKED", "FAILED_FINAL", "COMPLETED", "DRAFT_PR_CREATED",
        }:
            return
        task_ids = read_agent_task_ids(conn, run_id=run_id)
        task_id = task_ids.get("free_single_agent") or task_ids.get("paid_single_agent")
        agent_id = (
            "free_single_agent"
            if task_ids.get("free_single_agent")
            else "paid_single_agent"
            if task_ids.get("paid_single_agent")
            else "orchestrator"
        )
        transition_agent_run(
            conn,
            user_id=job.user_id,
            run_id=run_id,
            status="BLOCKED",
            source="agents-sdk",
            trace_id=str(getattr(run, "trace_id", "") or f"trace-{job.job_id}"),
            reason=blocker,
            next_action=next_action,
            evidence_kind=stage,
            evidence_summary=(
                "The linked repository job entered a blocked terminal state; "
                "the persisted agent run was synchronized to BLOCKED."
            ),
            evidence_payload={
                "jobId": job.job_id,
                "workspaceId": str(job.workspace_id or job.job_id),
                "repositoryJobStatus": "blocked",
                "repositoryBlockerStage": stage,
                "rawModelOutputPersisted": False,
            },
            agent_id=agent_id,
            task_id=task_id,
        )
    except Exception as exc:
        rollback = getattr(conn, "rollback", None)
        if callable(rollback):
            rollback()
        _LOGGER.warning(
            "repository agent-run terminal synchronization failed job=%s type=%s",
            job.job_id,
            type(exc).__name__,
        )


def cancel_repository_execution(
    conn: Any,
    *,
    job: StoredSovereignAgentJob,
) -> StoredSovereignAgentJob:
    """Stop the persisted Sovereign-local job without contacting another executor."""
    if job.status in {"completed", "failed", "blocked", "cleaned"}:
        return job
    blocker = "Cancelled by owner; Sovereign-local-runner will perform no further work."
    update_agent_job_state(
        conn,
        job_id=job.job_id,
        status="blocked",
        blocker=blocker,
    )
    append_agent_event(conn, job.job_id, SovereignAgentEvent(
        stage="sovereign_executor_cancelled",
        level="warning",
        message="Owner cancellation recorded locally; no external executor cancellation is required.",
    ))
    _synchronize_linked_agent_run_blocked(
        conn,
        job=job,
        blocker=blocker,
        stage="sovereign_executor_cancelled",
        next_action="RUN_CANCELLED",
    )
    return read_agent_job(conn, user_id=job.user_id, job_id=job.job_id) or job


def _block_job(conn: Any, job: StoredSovereignAgentJob, reason: str, stage: str) -> StoredSovereignAgentJob:
    blocker = sanitize_agent_text(reason, 1200) or "Repository execution blocked."
    update_agent_job_state(conn, job_id=job.job_id, status="blocked", blocker=blocker)
    append_agent_event(conn, job.job_id, SovereignAgentEvent(
        stage=stage,
        level="warning",
        message=blocker,
    ))
    _synchronize_linked_agent_run_blocked(
        conn,
        job=job,
        blocker=blocker,
        stage=stage,
    )
    return read_agent_job(conn, user_id=job.user_id, job_id=job.job_id) or job


def _require_repository_effect_authority(conn: Any, *, job: StoredSovereignAgentJob) -> bool:
    """Resolve this job's canonical, current permission before executor effects."""
    binding = read_repository_job_permission_binding(conn, job_id=job.job_id)
    if binding is None:
        return False
    latest = read_latest_permission_receipt(conn, permission_id=str(binding.get("permission_id") or ""))
    if latest is None:
        raise RevocationClosureError("repository job permission authority is unreadable")
    receipt, _sequence = latest
    expected_parameters = {
        "job_id": job.job_id, "repository": job.repo_url, "branch": job.branch,
        "mission_sha256": canonical_sha256({"mission": job.mission}),
    }
    if "execution_mode" in receipt.normalized_parameters:
        mode = receipt.normalized_parameters["execution_mode"]
        if mode not in {"free", "paid"}:
            raise RevocationClosureError("repository permission execution mode is invalid")
        expected_parameters["execution_mode"] = mode
    if (
        binding.get("job_id") != job.job_id
        or binding.get("workflow_run_id") != f"repo-run-{job.job_id}"
        or receipt.binding.workflow_run_id != binding.get("workflow_run_id")
        or receipt.permission_id != binding.get("permission_id")
        or receipt.receipt_hash != binding.get("approved_receipt_hash")
        or receipt.binding.owner_identity != str(job.user_id)
        or receipt.binding.tenant_or_org_identity != str(job.user_id)
        or receipt.binding.repository_identity != job.repo_url
        or receipt.binding.workspace_id != str(job.workspace_id or job.job_id)
        or receipt.tool_name != "sovereign-local-runner"
        or receipt.capability != "repository.sovereign-execute"
        or receipt.step_id != "repository-sovereign-execute"
        or receipt.normalized_parameters != expected_parameters
        or receipt.parameters_hash != canonical_sha256(expected_parameters)
        or receipt.valid_until_epoch <= int(time.time())
    ):
        raise RevocationClosureError("repository job permission is stale or bound to another scope")
    head = read_permission_authority_head(conn, permission_id=receipt.permission_id)
    require_live_permission(receipt, head)
    return True


def read_repository_execution_mode(conn: Any, *, job: StoredSovereignAgentJob) -> str:
    """The immutable permission parameters bind Paid; legacy jobs remain Free."""
    binding = read_repository_job_permission_binding(conn, job_id=job.job_id)
    if binding is None:
        return "free"
    latest = read_latest_permission_receipt(conn, permission_id=str(binding.get("permission_id") or ""))
    if latest is None:
        raise RepositoryExecutionError("repository_execution_mode_unreadable")
    receipt, _ = latest
    if (receipt.binding.owner_identity != str(job.user_id)
            or receipt.normalized_parameters.get("job_id") != job.job_id):
        raise RepositoryExecutionError("repository_execution_mode_scope_mismatch")
    mode = receipt.normalized_parameters.get("execution_mode", "free")
    if mode not in {"free", "paid"}:
        raise RepositoryExecutionError("repository_execution_mode_invalid")
    return mode


def _ensure_local_single_agent_run(
    get_connection: ConnectionFactory,
    *,
    job: StoredSovereignAgentJob,
    execution_mode: str = "free",
) -> tuple[str, str, str]:
    """Create or reuse exactly one persisted Agents-SDK run for this repository job."""
    run_id = f"repo-{job.job_id}"
    session_key = f"repo-session-{job.job_id}"
    trace_id = f"repo-trace-{job.job_id}"
    conn = get_connection()
    try:
        run = read_agent_run(conn, user_id=job.user_id, run_id=run_id)
        if run is None:
            created = create_agent_run(
                conn,
                user_id=job.user_id,
                run_id=run_id,
                session_key=session_key,
                mission=job.mission,
                supplied_evidence="",
                trace_id=trace_id,
                max_active_specialists=1,
                max_iterations=2,
                job_id=job.job_id,
            )
            evidence_id = created["evidenceId"]
            trace_id = created["traceId"]
        else:
            evidence_id = run.evidence_id
            trace_id = run.trace_id
        task_ids = read_agent_task_ids(conn, run_id=run_id)
        agent_id = "paid_single_agent" if execution_mode == "paid" else "free_single_agent"
        task_id = task_ids.get(agent_id)
        if not task_id:
            task_id = create_repository_single_agent_task(
                conn,
                run_id=run_id,
                evidence_id=evidence_id,
                write_confirmed=True,
                execution_mode=execution_mode,
            )
        transition_agent_run(
            conn,
            user_id=job.user_id,
            run_id=run_id,
            status="RUNNING",
            source="agents-sdk",
            trace_id=trace_id,
            reason="Sovereign-local-runner admitted the repository mission to the foreground single agent.",
            next_action=f"WAIT_FOR_{execution_mode.upper()}_SINGLE_AGENT",
            evidence_kind="repository_execution_started",
            evidence_summary=f"A persisted {execution_mode} single-agent run owns the isolated repository workspace.",
            evidence_payload={
                "jobId": job.job_id,
                "workspaceId": str(job.workspace_id or job.job_id),
                "executor": "sovereign-local-runner",
                "externalExecutor": False,
                "backgroundAgents": 0,
                "executionMode": execution_mode,
            },
            agent_id=agent_id,
            task_id=task_id,
        )
        return run_id, trace_id, task_id
    finally:
        close = getattr(conn, "close", None)
        if callable(close):
            close()


def _submit_after_claim(
    conn: Any,
    *,
    job: StoredSovereignAgentJob,
    claim_ref: str,
    retry: bool,
    workspace_root: Path | None = None,
    get_connection: ConnectionFactory | None = None,
) -> StoredSovereignAgentJob:
    try:
        if not _require_repository_effect_authority(conn, job=job):
            return _block_job(
                conn,
                job,
                "Repository effect path is not bound to a live canonical permission; submit is blocked.",
                "repository_permission_unbound",
            )
    except RevocationClosureError as exc:
        return _block_job(
            conn,
            job,
            f"REVOKED_BEFORE_SOVEREIGN_EFFECT: {exc}",
            "repository_revocation_blocked",
        )

    workspace_id = str(job.workspace_id or job.job_id)
    resolved_connection_factory = get_connection or (lambda: conn)
    repo_path = repo_dir_for_workspace(workspace_id, workspace_root)
    if not repo_path.is_dir() or not (repo_path / ".git").is_dir():
        return _block_job(
            conn,
            job,
            "Sovereign executor workspace repository is unavailable; no external executor fallback is allowed.",
            "sovereign_executor_workspace_missing",
        )

    append_agent_event(conn, job.job_id, SovereignAgentEvent(
        stage="sovereign_executor_started",
        level="success",
        message="Sovereign-local-runner owns repository execution; no external executor is used.",
    ))
    update_agent_job_state(
        conn,
        job_id=job.job_id,
        status="running",
        workspace_id=workspace_id,
        clear_blocker=True,
    )

    try:
        execution_mode = read_repository_execution_mode(conn, job=job)
        agent_id = "paid_single_agent" if execution_mode == "paid" else "free_single_agent"
        run_id, trace_id, task_id = _ensure_local_single_agent_run(
            resolved_connection_factory,
            job=job,
            execution_mode=execution_mode,
        )
        resolution = load_execution_resolution(
            resolved_connection_factory,
            user_id=job.user_id,
            requested_mode=execution_mode,
        )
        expected_profiles = {PAID_SWARM_PROFILE} if execution_mode == "paid" else {FREE_SINGLE_AGENT_PROFILE, FREE_SWARM_PROFILE}
        if resolution is None or resolution.profile_id not in expected_profiles:
            raise RepositoryExecutionError(f"NO_VERIFIED_{execution_mode.upper()}_SINGLE_AGENT_ROUTE")
        if not resolution.repository_execution_allowed:
            raise RepositoryExecutionError("REPOSITORY_EXECUTION_NOT_ALLOWED_FOR_FREE_SINGLE_AGENT")
        repository_toolset = BoundRepositoryToolset(
            get_connection=resolved_connection_factory,
            user_id=job.user_id,
            run_id=run_id,
            job_id=job.job_id,
            task_ids_by_agent={agent_id: task_id},
            workspace_root=repo_path.parent.parent,
            write_confirmed=True,
        )
        free_route_failover_count = 0

        def stage_observer(stage: dict[str, object]) -> dict[str, str]:
            stage_conn = resolved_connection_factory()
            try:
                return record_agent_stage_event(
                    stage_conn,
                    user_id=job.user_id,
                    run_id=run_id,
                    trace_id=trace_id,
                    agent_id=str(stage.get("agentId") or agent_id),
                    event_type=str(stage.get("eventType") or "agent_stage"),
                    status=str(stage.get("status") or "RUNNING"),
                    summary=str(stage.get("summary") or "Sovereign agent stage changed."),
                    next_action=str(stage.get("nextAction") or "WAIT_FOR_FREE_SINGLE_AGENT"),
                    evidence_payload={
                        "jobId": job.job_id,
                        "executor": "sovereign-local-runner",
                        "loop": stage.get("loop"),
                        "repositoryExecution": True,
                        "executionMode": execution_mode,
                        "rawModelOutputPersisted": False,
                    },
                    task_id=task_id,
                )
            finally:
                close = getattr(stage_conn, "close", None)
                if callable(close):
                    close()

        mission_intent = MissionIntent(
            mode="repository_execution",
            normalized_goal=job.mission[:2000],
            requires_online_tools=True,
            requires_repository_workspace=True,
            learning_scope=[],
            confidence=1.0,
        )
        # One budget for the whole Free rotation. Paid settlement owns its lifetime.
        deadline = (time.monotonic() + _bounded_env_seconds(
            "SOVEREIGN_REPOSITORY_FREE_TIMEOUT_SECONDS", 900, 60, 3600,
        )) if execution_mode == "free" else None
        while True:
            if free_route_failover_count:
                current = read_agent_job(conn, user_id=job.user_id, job_id=job.job_id)
                if not current or current.external_ref != claim_ref or current.status != "running":
                    if current:
                        return current
                    raise RepositoryExecutionError("Repository claim readback missing.")
                if not _require_repository_effect_authority(conn, job=current):
                    raise RepositoryExecutionError("No current permission for another route.")
            model = route_provider_model(resolution.primary_route)
            if not model:
                raise RepositoryExecutionError("RESOLVED_FREE_AGENT_MODEL_MISSING")
            invocation_kwargs = dict(evidence="", model=model, intent=mission_intent,
                route=resolution.primary_route, stage_observer=stage_observer,
                repository_tool_factory=repository_toolset.tools_for_role, capability_tool_factory=None)
            try:
                if execution_mode == "paid":
                    # Only an explicit, persisted Paid permission can reach this billing owner.
                    billing = AgentStageBilling(get_connection=resolved_connection_factory, user_id=job.user_id,
                        run_id=run_id, trace_id=trace_id, route=resolution.primary_route, requested_mode="paid", allow_premium=True)
                    invocation = lambda: run_paid_single_agent(job.mission, stage_billing=billing, **invocation_kwargs)
                else:
                    invocation = lambda: run_free_single_agent(job.mission, **invocation_kwargs)
                agent_result = asyncio.run(_run_with_executor_heartbeat(
                    invocation,
                    get_connection=resolved_connection_factory, job=job, run_id=run_id, claim_ref=claim_ref,
                    deadline=deadline,
                ))
                repository_summary = repository_toolset.summary()
                mutations = list(repository_summary.get("rolesWithMutations") or [])
                if str(agent_result.get("status") or "BLOCKED") == "COMPLETED" and not mutations:
                    if free_route_failover_count + 1 >= _MAX_FREE_ROUTE_ATTEMPTS:
                        raise RepositoryExecutionError("FREE_ROUTE_ATTEMPTS_EXHAUSTED: no verified change.")
                    next_resolution = (
                        advance_free_revolver_resolution(
                            resolution,
                            failed_route_id=str(resolution.primary_route.get("id") or ""),
                            reason="repository_free_route_completed_without_mutation_advanced_to_next_quota_scope",
                        )
                        if execution_mode == "free"
                        else None
                    )
                    if next_resolution is not None:
                        free_route_failover_count += 1
                        append_agent_event(conn, job.job_id, SovereignAgentEvent(
                            stage="sovereign_free_route_no_repository_effect_rotated",
                            level="warning",
                            message=(
                                "A FreeLLM candidate returned COMPLETED without a repository mutation; "
                                "Sovereign advanced to the next verified quota scope before closeout."
                            ),
                        ))
                        resolution = next_resolution
                        continue
                    return _block_job(
                        conn,
                        job,
                        (
                            "No verified FreeLLM candidate produced a repository mutation."
                            if execution_mode == "free"
                            else "The paid single-agent model completed without a repository mutation."
                        ),
                        "sovereign_executor_no_repository_effect",
                    )
                break
            except SwarmExecutionError as exc:
                if execution_mode != "free" or not exc.retryable:
                    raise
                repository_summary = repository_toolset.summary()
                if list(repository_summary.get("rolesWithMutations") or []):
                    # Never replay a model turn after a repository mutation may
                    # already have happened; exactly-once effects outrank failover.
                    raise
                if free_route_failover_count + 1 >= _MAX_FREE_ROUTE_ATTEMPTS:
                    raise RepositoryExecutionError("FREE_ROUTE_ATTEMPTS_EXHAUSTED: automatic replay stopped.") from exc
                failed_route_id = str(resolution.primary_route.get("id") or "")
                next_resolution = advance_free_revolver_resolution(
                    resolution,
                    failed_route_id=failed_route_id,
                    reason="repository_free_route_failed_advanced_to_next_quota_scope",
                )
                if next_resolution is None:
                    raise
                _record_repository_free_route_cooldown(
                    resolved_connection_factory,
                    resolution=resolution,
                    failure=exc,
                )
                free_route_failover_count += 1
                append_agent_event(conn, job.job_id, SovereignAgentEvent(
                    stage="sovereign_free_route_rotated",
                    level="warning",
                    message=(
                        "A FreeLLM candidate failed before repository mutation; "
                        "Sovereign advanced to the next verified quota scope."
                    ),
                ))
                resolution = next_resolution
        if str(agent_result.get("status") or "BLOCKED") != "COMPLETED":
            return _block_job(
                conn,
                job,
                str(agent_result.get("reason") or agent_result.get("blocker") or "Sovereign single-agent execution was blocked.")[:2000],
                "sovereign_executor_execution_blocked",
            )
        transition_conn = resolved_connection_factory()
        try:
            transition_agent_run(
                transition_conn,
                user_id=job.user_id,
                run_id=run_id,
                status="VERIFYING",
                source="agents-sdk",
                trace_id=trace_id,
                reason="Sovereign-local-runner completed the foreground model pass; repository evidence is being closed out.",
                next_action="VERIFY_SINGLE_AGENT_WORKSPACE_EVIDENCE",
                evidence_kind="repository_execution_completed",
                evidence_summary="Foreground single-agent model execution returned; Git, diff and regression closeout remains authoritative.",
                evidence_payload={
                    "jobId": job.job_id,
                    "executor": "sovereign-local-runner",
                    "repositoryExecutionPerformed": bool(agent_result.get("repositoryExecutionPerformed")),
                    "backgroundAgentsStarted": 0,
                    "rawModelOutputPersisted": False,
                    "executionMode": execution_mode,
                    "freeRouteFailoverCount": free_route_failover_count,
                },
                agent_id=agent_id,
                task_id=task_id,
            )
        finally:
            close = getattr(transition_conn, "close", None)
            if callable(close):
                close()
    except AgentBillingError as exc:
        return _block_job(conn, job,
            f"{exc.family}; requiredCredits={exc.required_credits}; availableProviderFundedCredits={exc.available_credits}",
            "sovereign_executor_billing_blocked")
    except Exception as exc:
        return _block_job(
            conn,
            job,
            sanitize_agent_text(str(exc), 2000) or "Sovereign-local-runner execution failed closed.",
            "sovereign_executor_execution_failed",
        )

    target_ref = f"sovereign-local-runner:{'retry:' if retry else ''}{job.job_id}"
    if not compare_and_swap_agent_job_external_ref(
        conn,
        job_id=job.job_id,
        expected_ref=claim_ref,
        new_ref=target_ref,
    ):
        return _block_job(
            conn,
            job,
            "Sovereign executor binding could not be finalized; refusing duplicate execution.",
            "sovereign_executor_binding_finalize_failed",
        )

    append_agent_event(conn, job.job_id, SovereignAgentEvent(
        stage="sovereign_executor_bound",
        level="success",
        message=(
            "Sovereign-local-runner bound for restart recovery after verified model execution."
            if retry
            else "Sovereign-local-runner bound as the sole repository executor after verified foreground execution."
        ),
    ))
    return read_agent_job(conn, user_id=job.user_id, job_id=job.job_id) or job


def _bind_repository_execution_permission(
    conn: Any,
    *,
    job: StoredSovereignAgentJob,
    expected_head_sha: str,
    execution_mode: str = "free",
) -> None:
    if execution_mode not in {"free", "paid"}:
        raise RepositoryExecutionError("repository_permission_execution_mode_invalid")
    if not expected_head_sha:
        append_agent_event(conn, job.job_id, SovereignAgentEvent(
            stage="repository_revocation_uncovered",
            level="warning",
            message=(
                "SRCC revocation coverage is unavailable because this repository mission "
                "was not bound to an exact expectedHeadSha."
            ),
        ))
        return

    from .durable_workflow import WorkflowState
    step = WorkflowStep(
        step_id="repository-sovereign-execute",
        kind=StepKind.TOOL_MUTATION,
        allowed_from=(WorkflowState.READY,),
        allowed_to=(WorkflowState.RUNNING,),
        permission_required=True,
        capability="repository.sovereign-execute",
        timeout_seconds=3600,
        max_attempts=2,
        idempotency_key=f"repository-submit:{job.job_id}",
        required_readback_kinds=("sovereign_local_execution",),
    )
    definition = WorkflowDefinition.create(
        workflow_id=f"repository-execution-{job.job_id}",
        steps=(step,),
    )
    binding = WorkflowBinding(
        workflow_run_id=f"repo-run-{job.job_id}",
        workflow_definition_hash=definition.definition_hash,
        owner_identity=str(job.user_id),
        tenant_or_org_identity=str(job.user_id),
        repository_identity=job.repo_url,
        workspace_id=str(job.workspace_id or job.job_id),
        base_revision=expected_head_sha,
        head_revision=expected_head_sha,
    )
    persist_workflow_run(conn, binding)
    requested = create_permission_request(
        binding=binding,
        definition=definition,
        step_id=step.step_id,
        tool_name="sovereign-local-runner",
        parameters={
            "job_id": job.job_id,
            "repository": job.repo_url,
            "branch": job.branch,
            "mission_sha256": canonical_sha256({"mission": job.mission}),
            **({"execution_mode": "paid"} if execution_mode == "paid" else {}),
        },
        expected_changed_paths=(),
        valid_until_epoch=int(time.time()) + 21600,
        max_attempts=2,
    )
    append_permission_receipt(conn, receipt=requested, sequence=0)
    approved = approve_permission(
        requested,
        approver_identity=f"owner-{job.user_id}",
        approval_source="repository-run-owner-session",
        observed_epoch=int(time.time()),
    )
    append_permission_receipt(conn, receipt=approved, sequence=1)
    bind_repository_job_permission(conn, job_id=job.job_id, approved_receipt=approved)
    append_agent_event(conn, job.job_id, SovereignAgentEvent(
        stage="repository_permission_bound",
        level="success",
        message="Repository submit authority is bound to an append-only permission chain.",
    ))


def _reserve_repository_submission(
    conn: Any, user_id: str, payload: dict[str, Any],
) -> tuple[StoredSovereignAgentJob | None, SovereignAgentEvent]:
    """Bind the normalized intent to the existing job row before any workspace.

    The first create_agent_job_record commit publishes the binding and releases
    the transaction lock together. Concurrent requests never start a second
    clone. No session locks, new queue, or user-supplied workspace identity.
    """
    digest = canonical_sha256({"owner": str(uuid.UUID(user_id)), "request": payload})
    marker = SovereignAgentEvent(stage="repository_submission_bound", level="info", message=digest)
    if getattr(conn, "autocommit", False):
        raise RepositoryExecutionError("Repository admission requires a transaction.")
    with conn.cursor() as cur:
        lock_key = int.from_bytes(bytes.fromhex(digest[:16]), "big", signed=True)
        cur.execute("SELECT pg_try_advisory_xact_lock(%s::bigint) AS acquired", (lock_key,))
        if not cur.fetchone()["acquired"]:
            raise RepositoryExecutionError("Repository submission in progress. Read back the existing job.")
        cur.execute(
            """
            SELECT * FROM sovereign_agent_jobs
            WHERE user_id = %s::uuid
              AND executor = 'sovereign-local-runner'
              AND (
                status IN ('queued','provisioning','running','validating','waiting-for-user')
                OR (status IN ('blocked','failed') AND updated_at >= NOW() - INTERVAL '12 hours')
                OR (status = 'completed' AND updated_at >= NOW() - INTERVAL '1 minute')
              )
              AND events @> jsonb_build_array(jsonb_build_object('stage', %s::text, 'message', %s::text))
            ORDER BY created_at DESC, job_id DESC LIMIT 1
            """,
            (user_id, marker.stage, marker.message),
        )
        row = cur.fetchone()
    if row:
        conn.commit()
        return stored_job_from_row(row), marker
    return None, marker


def _block_interrupted_job(
    conn: Any, *, user_id: str, job_id: str, expected_ref: str | None, stage: str, exc: Exception,
) -> StoredSovereignAgentJob:
    """Close a broken handoff without replaying effects or overwriting cancellation."""
    conn.rollback()
    with conn.cursor() as cur:
        cur.execute(
            """SELECT * FROM sovereign_agent_jobs
               WHERE user_id = %s::uuid AND job_id = %s FOR UPDATE""", (user_id, job_id),
        )
        row = cur.fetchone()
    if not row:
        conn.rollback()
        raise RepositoryExecutionError("Repository submission was not persisted.") from exc
    job = stored_job_from_row(row)
    if job.status not in {"queued", "provisioning", "running", "validating"} or job.external_ref != expected_ref:
        conn.commit()
        return job
    return _block_job(conn, job, f"{stage}: {type(exc).__name__}. Automatic replay stopped.", stage)


def start_repository_execution(
    conn: Any,
    *,
    user_id: str,
    body: dict[str, Any],
    workspace_root: Path | None = None,
) -> StoredSovereignAgentJob:
    """Persist one Sovereign-local repository job and queue its local execution."""

    if "githubAccessToken" in body:
        raise RepositoryExecutionError("GITHUB_CREDENTIAL_FORBIDDEN_ON_EXECUTION")

    # Reject capacity pressure before GitHub lookups, DB writes or a new clone.
    # The lower workspace and clone gates recheck under the same filesystem lock.
    try:
        with admit_workspace_operation(workspace_root or configured_workspace_root(), creates_workspace=True):
            pass
    except WorkspaceCapacityError as exc:
        raise RepositoryExecutionError(f"HOST_WORKSPACE_ADMISSION_BLOCKED:{exc}") from exc

    payload = _normalized_repository_payload(body)
    if not str(payload.get("expectedHeadSha") or "").strip():
        payload["expectedHeadSha"] = _resolve_expected_head_sha(
            str(payload.get("repoUrl") or "").strip(),
            str(payload.get("branch") or "main").strip() or "main",
        )
    existing, marker = _reserve_repository_submission(conn, user_id, payload)
    if existing is not None:
        return existing
    job_id = generate_agent_job_id()
    try:
        return _provision_repository_submission(
            conn, user_id=user_id, job_id=job_id, payload=payload, marker=marker, workspace_root=workspace_root,
        )
    except Exception as exc:
        return _block_interrupted_job(
            conn, user_id=user_id, job_id=job_id, expected_ref=None,
            stage="repository_admission_interrupted", exc=exc,
        )


def _provision_repository_submission(
    conn: Any, *, user_id: str, job_id: str, payload: dict[str, Any],
    marker: SovereignAgentEvent, workspace_root: Path | None,
) -> StoredSovereignAgentJob:
    lifecycle = create_sovereign_agent_job(
        conn,
        user_id=user_id,
        job_id=job_id,
        submission_events=(marker,),
        payload=payload,
        workspace_root=workspace_root,
        provision_workspace=True,
        clone_repo=True,
    )
    job = read_agent_job(conn, user_id=user_id, job_id=lifecycle.job_id)
    if job is None:
        raise RepositoryExecutionError("persisted repository job readback is missing")
    if job.status == "provisioning":
        update_agent_job_state(
            conn,
            job_id=job.job_id,
            status="running",
            workspace_id=str(job.workspace_id or job.job_id),
            clear_blocker=True,
        )
        append_agent_event(conn, job.job_id, SovereignAgentEvent(
            stage="sovereign_repository_checked_out",
            level="success",
            message="Sovereign-local-runner owns repository checkout and execution inside the isolated workspace.",
        ))
        job = read_agent_job(conn, user_id=user_id, job_id=job.job_id) or job
    if job.status != "running":
        return job

    append_agent_event(conn, job.job_id, SovereignAgentEvent(
        stage="repository_execution_contract_bound",
        level="success",
        message=(
            "Repository execution contract bound: Sovereign persists the job, repository state and evidence; "
            "sovereign-local-runner is the sole executor and no external execution worker is allowed."
        ),
    ))
    job = read_agent_job(conn, user_id=user_id, job_id=job.job_id) or job

    # Mandatory read-only MIHA code-hunt sits between frontend submission and
    # durable executor admission. A failed evidence readback never queues Git work.
    try:
        miha_receipt = run_repository_miha_code_hunt(
            job, workspace_root=workspace_root,
            expected_head_sha=str(payload.get("expectedHeadSha") or "").lower(),
        )
        miha_digest = persist_repository_miha_code_hunt(conn, job_id=job.job_id, receipt=miha_receipt)
    except Exception as exc:
        conn.rollback()
        code = str(exc) if isinstance(exc, MihaCodeHuntError) else ""
        if not re.fullmatch(r"MIHA_[A-Z_]{1,80}", code):
            code = type(exc).__name__
        return _block_job(conn, job,
            f"MIHA_PREEXECUTION_NOT_VERIFIED: {code}",
            "miha_preexecution_blocked")
    append_agent_event(conn, job.job_id, SovereignAgentEvent(
        stage="miha_preexecution_verified", level="success",
        message=f"Read-only code hunt verified against exact repository revision; receipt sha256:{miha_digest}.",
    ))

    _bind_repository_execution_permission(
        conn,
        job=job,
        expected_head_sha=str(payload.get("expectedHeadSha") or "").strip().lower(),
        execution_mode=str(payload.get("executionMode") or "free"),
    )

    pending_ref = _pending_submit_ref(job.job_id)
    if not compare_and_swap_agent_job_external_ref(
        conn,
        job_id=job.job_id,
        expected_ref=None,
        new_ref=pending_ref,
    ):
        return read_agent_job(conn, user_id=user_id, job_id=job.job_id) or job
    append_agent_event(conn, job.job_id, SovereignAgentEvent(
        stage="sovereign_local_execution_queued",
        level="info",
        message="Sovereign-local-runner execution was durably queued for the server-owned reconciler.",
    ))
    return read_agent_job(conn, user_id=user_id, job_id=job.job_id) or job


def _submit_pending_repository_job(
    conn: Any,
    *,
    job: StoredSovereignAgentJob,
    workspace_root: Path | None = None,
    get_connection: ConnectionFactory | None = None,
) -> StoredSovereignAgentJob:
    """Claim and execute one durable local repository run outside the HTTP request."""

    pending_ref = str(job.external_ref or "")
    if job.status != "running" or not pending_ref.startswith(_EXECUTOR_PENDING_PREFIX):
        return job
    claim_ref = _claim("submit", job.job_id)
    if not compare_and_swap_agent_job_external_ref(
        conn,
        job_id=job.job_id,
        expected_ref=pending_ref,
        new_ref=claim_ref,
    ):
        return read_agent_job(conn, user_id=job.user_id, job_id=job.job_id) or job
    try:
        claimed = read_agent_job(conn, user_id=job.user_id, job_id=job.job_id)
        if claimed is None:
            raise RepositoryExecutionError("Claimed repository job is missing.")
    except Exception as exc:
        return _block_interrupted_job(
            conn, user_id=job.user_id, job_id=job.job_id, expected_ref=claim_ref,
            stage="repository_claim_readback_interrupted", exc=exc,
        )
    if claimed.status != "running" or claimed.external_ref != claim_ref:
        return claimed
    try:
        return _submit_after_claim(
            conn,
            job=claimed,
            claim_ref=claim_ref,
            retry=False,
            workspace_root=workspace_root,
            get_connection=get_connection,
        )
    except Exception as exc:
        # Never turn a claimed submit into an invisible perpetual RUNNING job.
        # Retain the claim to prevent duplicate effects; expose only the error type.
        rollback = getattr(conn, "rollback", None)
        if callable(rollback):
            rollback()
        return _block_job(
            conn, claimed,
            f"Sovereign-local-runner submit failed closed ({type(exc).__name__}); no automatic replay is allowed.",
            "sovereign_executor_submit_failed",
        )


def _safe_regression_commands(recommended: object) -> tuple[str, ...]:
    text = str(recommended or "").strip()
    if not text:
        return ()
    candidates = [segment.strip() for segment in text.split("&&")]
    for candidate in candidates:
        tokens = candidate.split()
        if (not tokens or any(token in _SHELL_CONTROL_TOKENS for token in tokens)
                or not any(tuple(tokens[:len(prefix)]) == prefix for prefix in _ALLOWED_REGRESSION_PREFIXES)):
            raise RepositoryExecutionError("Regression plan contains an unsupported command. No partial run.")
    return tuple(candidates)


def _has_passing_tests(output: str) -> bool:
    """Require a positive test count, separate from a successful type check or process exit."""
    text = re.sub(r"\x1b\[[0-9;]*m", "", output)
    return bool(re.search(
        r"(?im)^(?:"
        r"\s*(?:=+\s*)?(?:\d+ (?:skipped|deselected|xfailed), )*[1-9]\d* passed\b"
        r"|\s*Tests:?\s+(?:[^\n]*?\s)?[1-9]\d* passed\b"
        r"|# pass [1-9]\d*\s*$"
        r"|ok\s+\S+\s+(?:[0-9.]+s|\(cached\))\s*$"
        r"|test result: ok\. [1-9]\d* passed; 0 failed"
        r"|SOVEREIGN_(?:VITEST_SUMMARY|FRONTEND_GATE_STAGE) [^\n]*\bfailed=0 passed=[1-9]\d*\b"
        r")", text,
    ))


def _documentation_only_changed_files(changed_files: object) -> tuple[str, ...] | None:
    if not isinstance(changed_files, (tuple, list)) or not changed_files:
        return None
    normalized: list[str] = []
    for value in changed_files:
        relative = str(value or "").strip()
        try:
            safe = validate_workspace_relative_path(relative)
        except Exception:
            return None
        path = Path(safe)
        if path.suffix.lower() not in _DOCUMENTATION_SUFFIXES:
            return None
        if path.name not in _DOCUMENTATION_ROOT_FILES and (not path.parts or path.parts[0] not in {"docs", ".github"}):
            return None
        normalized.append(safe)
    return tuple(normalized)


def _documentation_regression(
    job: StoredSovereignAgentJob,
    changed_files: object,
    workspace_root: Path | None,
) -> tuple[bool, str] | None:
    documentation = _documentation_only_changed_files(changed_files)
    if documentation is None:
        return None
    try:
        repository = repo_dir_for_workspace(str(job.workspace_id or job.job_id), workspace_root).resolve()
        if not repository.is_dir() or repository.is_symlink():
            return False, "Documentation regression could not verify the repository workspace."
        readme_verified = False
        for relative in documentation:
            target = (repository / relative).resolve()
            if repository not in target.parents or target.is_symlink() or not target.is_file():
                return False, "Documentation regression found an invalid changed-file path."
            if target.stat().st_size > _MAX_DOCUMENTATION_REGRESSION_BYTES:
                return False, "Documentation regression changed-file size exceeds the bounded limit."
            text = target.read_text(encoding="utf-8", errors="strict")
            if "\x00" in text:
                return False, "Documentation regression rejected binary content."
            if Path(relative).name == "README.md":
                lines = text.splitlines()
                if not lines or not lines[0].startswith("# "):
                    return False, "Documentation regression requires README.md to preserve its first Markdown heading."
                readme_verified = True
        summary = (
            f"documentation-regression: {len(documentation)} UTF-8 documentation file(s) verified"
            + ("; README heading preserved" if readme_verified else "")
        )
        return True, summary
    except (OSError, UnicodeError, ValueError):
        return False, "Documentation regression could not read the changed documentation safely."


def _closeout_repository_job(
    conn: Any,
    *,
    job: StoredSovereignAgentJob,
    claim_ref: str,
    bound_ref: str,
    workspace_root: Path | None,
) -> StoredSovereignAgentJob:
    status_result = run_agent_job_tool(job, "git-status", {}, workspace_root)
    if status_result.status != "done" or not status_result.changed_files:
        return _block_job(
            conn,
            job,
            status_result.blocker or status_result.error or "Sovereign-local-runner completed without workspace changes.",
            "repository_closeout_git_status_blocked",
        )

    diff_result = run_agent_job_tool(job, "diff", {"staged": False, "stat": False}, workspace_root)
    if diff_result.status != "done":
        return _block_job(
            conn,
            job,
            diff_result.blocker or diff_result.error or "Workspace diff readback failed.",
            "repository_closeout_diff_blocked",
        )
    patch, full_diff_result = git_diff_full(
        str(job.workspace_id or job.job_id),
        workspace_root,
        max_bytes=_MAX_CLOSEOUT_DIFF_BYTES,
        max_files=_MAX_CLOSEOUT_CHANGED_FILES,
    )
    if full_diff_result.status != "done" or not patch.strip():
        return _block_job(
            conn,
            job,
            full_diff_result.blocker or "Workspace diff is missing.",
            "repository_closeout_diff_missing",
        )

    check_result = git_diff_check(str(job.workspace_id or job.job_id), workspace_root)
    if check_result.status != "done":
        return _block_job(
            conn,
            job,
            check_result.blocker or "git diff --check failed.",
            "repository_closeout_diff_check_blocked",
        )

    janitor = run_agent_job_tool(
        job,
        "janitor",
        {
            "mode": "scan",
            "paths": list(status_result.changed_files),
            "maxFindings": 50,
            "maxFiles": _MAX_CLOSEOUT_CHANGED_FILES,
            "explainWithLocalModel": False,
        },
        workspace_root,
    )
    if janitor.status != "done":
        return _block_job(
            conn,
            job,
            janitor.blocker or janitor.error or "Janitor scan failed.",
            "repository_closeout_janitor_blocked",
        )
    severity_counts = janitor.metadata.get("severityCounts") if isinstance(janitor.metadata, dict) else {}
    if isinstance(severity_counts, dict) and int(severity_counts.get("critical") or 0) > 0:
        return _block_job(
            conn,
            job,
            "Janitor found a critical repository defect in the changed surface.",
            "repository_closeout_janitor_critical",
        )

    # Observed work remains evidence even when the following regression blocks.
    # Do not require passing tests before reporting real workspace changes.
    diff_summary = sanitize_agent_text(patch.decode("utf-8", errors="replace"), 4000)
    update_agent_job_state(
        conn,
        job_id=job.job_id,
        status="running",
        changed_files=status_result.changed_files,
        diff_summary=diff_summary,
    )
    append_agent_event(conn, job.job_id, SovereignAgentEvent(
        stage="repository_regression_started",
        level="info",
        message=(
            f"Observed {len(status_result.changed_files)} changed file(s) in the shared workspace. "
            "Diff and Janitor checks passed; independent regression is now pending."
        ),
    ))
    job = read_agent_job(conn, user_id=job.user_id, job_id=job.job_id) or job

    documentation_regression = _documentation_regression(job, status_result.changed_files, workspace_root)
    test_outputs: list[str] = []
    if documentation_regression is not None:
        documentation_passed, documentation_summary = documentation_regression
        if not documentation_passed:
            return _block_job(
                conn,
                job,
                documentation_summary,
                "repository_closeout_documentation_regression_blocked",
            )
        test_outputs.append(documentation_summary)
    else:
        try:
            commands = _safe_regression_commands(
                janitor.metadata.get("recommendedTestCommand") if isinstance(janitor.metadata, dict) else None
            )
        except RepositoryExecutionError as exc:
            return _block_job(conn, job, str(exc), "repository_closeout_regression_blocked")
        tests_observed = False
        for command in commands or ("",):
            parameters = {"timeout": 600, "verbose": True}
            if command:
                parameters["command"] = command
            test_result = run_agent_job_tool(job, "test", parameters, workspace_root)
            label = command or "Auto-detected regression"
            if test_result.status != "done" or test_result.exit_code != 0:
                return _block_job(
                    conn, job, test_result.blocker or test_result.error or f"Regression failed: {label}",
                    "repository_closeout_regression_blocked",
                )
            output = str(test_result.output or "").strip()
            if command not in {"pnpm run type-check", "npm run type-check"}:
                if not _has_passing_tests(output):
                    return _block_job(
                        conn, job, f"NO_TESTS_EXECUTED_OR_UNVERIFIED: {label}. No positive test summary.",
                        "repository_closeout_regression_blocked",
                    )
                tests_observed = True
            test_outputs.append(f"{label}: {output[-1500:]}")
        if not tests_observed:
            return _block_job(conn, job, "No test runner was verified.", "repository_closeout_regression_blocked")

    test_summary = sanitize_agent_text("\n".join(test_outputs), 4000)
    gate = evaluate_agent_evidence(EvidenceGateInput(
        job_id=job.job_id,
        changed_files=tuple(status_result.changed_files),
        diff_summary=diff_summary,
        test_summary=test_summary,
        can_prepare_draft_pr=True,
    ))
    if not gate.passed or not gate.can_prepare_draft_pr:
        return _block_job(
            conn,
            job,
            gate.reason or "Evidence Gate rejected repository closeout.",
            "repository_closeout_evidence_gate_blocked",
        )

    update_agent_job_state(
        conn,
        job_id=job.job_id,
        status="running",
        changed_files=status_result.changed_files,
        diff_summary=diff_summary,
        test_summary=test_summary,
        clear_blocker=True,
    )
    evidenced = read_agent_job(conn, user_id=job.user_id, job_id=job.job_id)
    if evidenced is None:
        raise RepositoryExecutionError("repository closeout job readback is missing")
    preparation = prepare_draft_pr(draft_pr_input_from_job(evidenced))
    if not preparation.allowed:
        return _block_job(
            conn,
            evidenced,
            "; ".join(preparation.blockers) or preparation.summary,
            "repository_closeout_draft_pr_prepare_blocked",
        )
    mark_draft_pr_prepared(
        conn,
        job_id=evidenced.job_id,
        head_branch=preparation.head_branch or "",
        base_branch=preparation.base_branch or "main",
        title=preparation.title or "Draft: Sovereign agent changes",
        body=preparation.body or "",
    )
    if not compare_and_swap_agent_job_external_ref(
        conn,
        job_id=evidenced.job_id,
        expected_ref=claim_ref,
        new_ref=bound_ref,
    ):
        prepared = read_agent_job(conn, user_id=evidenced.user_id, job_id=evidenced.job_id) or evidenced
        return _block_job(
            conn,
            prepared,
            "Draft-PR preparation succeeded but the Sovereign-local-runner closeout binding could not be restored.",
            "repository_closeout_binding_restore_failed",
        )
    append_agent_event(conn, evidenced.job_id, SovereignAgentEvent(
        stage="repository_ready_for_draft_pr",
        level="success",
        message="Sovereign independently verified workspace diff, regression, Janitor and Evidence Gate. Draft PR creation still requires the explicit user action.",
    ))
    return read_agent_job(conn, user_id=evidenced.user_id, job_id=evidenced.job_id) or evidenced


def reconcile_repository_execution(
    conn: Any,
    *,
    user_id: str,
    job_id: str,
    workspace_root: Path | None = None,
) -> StoredSovereignAgentJob | None:
    """Reconcile one Sovereign-local repository job without external polling."""

    job = read_agent_job(conn, user_id=user_id, job_id=job_id)
    if job is None or job.status != "running":
        return job
    external_ref = str(job.external_ref or "")
    if not external_ref.startswith(_EXECUTOR_PREFIX):
        return job
    if external_ref.startswith(_EXECUTOR_PENDING_PREFIX) or external_ref.startswith(_EXECUTOR_CLAIM_PREFIX):
        return job

    claim_ref = _claim("closeout", job.job_id)
    if not compare_and_swap_agent_job_external_ref(
        conn,
        job_id=job.job_id,
        expected_ref=external_ref,
        new_ref=claim_ref,
    ):
        return read_agent_job(conn, user_id=user_id, job_id=job_id) or job
    try:
        claimed = read_agent_job(conn, user_id=user_id, job_id=job_id)
        if claimed is None:
            raise RepositoryExecutionError("Claimed repository job is missing.")
        if claimed.status != "running" or claimed.external_ref != claim_ref:
            return claimed
        return _closeout_repository_job(
            conn,
            job=claimed,
            claim_ref=claim_ref,
            bound_ref=external_ref,
            workspace_root=workspace_root,
        )
    except Exception as exc:
        return _block_interrupted_job(
            conn, user_id=user_id, job_id=job_id, expected_ref=claim_ref,
            stage="repository_closeout_interrupted", exc=exc,
        )

def recover_stalled_repository_job_from_verified_readback(
    conn: Any,
    *,
    user_id: str,
    job_id: str,
    workspace_root: Path | None = None,
) -> tuple[StoredSovereignAgentJob | None, bool]:
    """Recover a blocked local job only when its workspace still contains real evidence."""
    job = read_agent_job(conn, user_id=user_id, job_id=job_id)
    if job is None:
        return None, False
    # A pending submission or an orphan claim cannot be promoted by a diff.
    # Only the job's own completed handoff is eligible for closeout.
    if (job.status != "blocked"
            or job.external_ref not in {_executor_ref(job_id), _executor_ref(job_id, retry=True)}
            or not str(job.blocker or "").startswith("SOVEREIGN_LOCAL_EXECUTION_STALLED")):
        return job, False
    status_result = run_agent_job_tool(job, "git-status", {}, workspace_root)
    if status_result.status != "done" or not status_result.changed_files:
        return job, False
    update_agent_job_state(conn, job_id=job.job_id, status="running", clear_blocker=True)
    append_agent_event(conn, job.job_id, SovereignAgentEvent(
        stage="self_healing_workspace_readback_recovered",
        level="success",
        message="Workspace readback proved real changes exist; Sovereign resumed canonical closeout without external execution.",
    ))
    recovered = reconcile_repository_execution(
        conn,
        user_id=user_id,
        job_id=job_id,
        workspace_root=workspace_root,
    )
    return recovered, bool(recovered and recovered.status not in {"blocked", "failed"})

def _close_reconciler_connection(conn: Any) -> None:
    close = getattr(conn, "close", None)
    if callable(close):
        close()


def reconcile_repository_jobs_once(
    *,
    get_connection: ConnectionFactory,
    workspace_root: Path | None = None,
    limit: int = 50,
) -> dict[str, int]:
    """Reconcile persisted Sovereign-local repository jobs without client-side execution."""

    listing_conn = get_connection()
    try:
        candidates = list_reconcilable_repository_jobs(listing_conn, limit=limit)
    finally:
        _close_reconciler_connection(listing_conn)

    reconciled = 0
    transient_failures = 0
    unexpected_failures = 0
    for candidate in candidates:
        conn = get_connection()
        try:
            if str(candidate.external_ref or "").startswith(_EXECUTOR_PENDING_PREFIX):
                _submit_pending_repository_job(
                    conn,
                    job=candidate,
                    workspace_root=workspace_root,
                    get_connection=get_connection,
                )
            else:
                reconcile_repository_execution(
                    conn,
                    user_id=candidate.user_id,
                    job_id=candidate.job_id,
                    workspace_root=workspace_root,
                )
            reconciled += 1
        except RepositoryExecutionTransientError:
            transient_failures += 1
        except Exception as exc:  # keep the daemon alive; no secret-shaped payload is logged
            unexpected_failures += 1
            _LOGGER.warning(
                "repository local-runner reconcile failed job=%s type=%s",
                candidate.job_id,
                type(exc).__name__,
            )
        finally:
            _close_reconciler_connection(conn)
    return {
        "scanned": len(candidates),
        "reconciled": reconciled,
        "transientFailures": transient_failures,
        "unexpectedFailures": unexpected_failures,
    }


def start_repository_reconciler(
    *,
    get_connection: ConnectionFactory,
    workspace_root: Path | None = None,
) -> bool:
    """Start one process-local daemon that owns Sovereign repository lifecycle reconciliation."""

    global _RECONCILER_THREAD
    with _RECONCILER_THREAD_LOCK:
        if _RECONCILER_THREAD is not None and _RECONCILER_THREAD.is_alive():
            return False

        def loop() -> None:
            while True:
                try:
                    reconcile_repository_jobs_once(
                        get_connection=get_connection,
                        workspace_root=workspace_root,
                    )
                except Exception as exc:
                    _LOGGER.warning(
                        "repository local-runner reconcile cycle failed type=%s",
                        type(exc).__name__,
                    )
                time.sleep(_repository_reconciler_poll_seconds())

        _RECONCILER_THREAD = threading.Thread(
            target=loop,
            name="sovereign-repository-local-reconciler",
            daemon=True,
        )
        _RECONCILER_THREAD.start()
        return True
