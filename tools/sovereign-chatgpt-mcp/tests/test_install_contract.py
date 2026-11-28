from __future__ import annotations

import ast
import json
import os
from pathlib import Path
import subprocess
import sys
import textwrap


ROOT = Path(__file__).resolve().parents[1]


def test_installer_has_valid_bash_syntax() -> None:
    result = subprocess.run(
        ["bash", "-n", str(ROOT / "deploy" / "install-on-vps.sh")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_legacy_predecessor_registry_capture_uses_real_fastmcp_contracts(tmp_path: Path) -> None:
    installer = (ROOT / "deploy" / "install-on-vps.sh").read_text("utf-8")
    marker = (
        'if ! "${PREVIOUS_MCP_REGISTRY_CAPTURE_COMMAND[@]}" <<\'PY\' '
        '> "$PREVIOUS_MCP_REGISTRY_FILE"\n'
    )
    capture_program = installer.split(marker, 1)[1].split("\nPY\n  then", 1)[0]

    module_root = tmp_path / "legacy-fastmcp"
    module_root.mkdir()
    (module_root / "launcher.py").write_text(
        textwrap.dedent(
            """
            from types import SimpleNamespace

            class ToolManager:
                def list_tools(self):
                    return [
                        SimpleNamespace(
                            name="workspace_prepare",
                            description="Create an isolated repository workspace.",
                            annotations=SimpleNamespace(
                                readOnlyHint=False,
                                destructiveHint=False,
                                idempotentHint=False,
                                openWorldHint=False,
                            ),
                            parameters={"type": "object", "additionalProperties": False},
                            output_schema={"type": "object"},
                        ),
                        SimpleNamespace(
                            name="repository_issue_list",
                            description="List current open GitHub issues with authenticated readback.",
                            annotations=SimpleNamespace(
                                readOnlyHint=True,
                                destructiveHint=False,
                                idempotentHint=True,
                                openWorldHint=True,
                            ),
                            parameters={"type": "object"},
                            output_schema={"type": "object"},
                        ),
                    ]

            mcp = SimpleNamespace(_tool_manager=ToolManager())
            """
        ).strip()
        + "\n",
        "utf-8",
    )

    result = subprocess.run(
        [sys.executable, "-c", capture_program],
        cwd=module_root,
        env={**os.environ, "PYTHONPATH": str(module_root)},
        capture_output=True,
        text=True,
        check=False,
        timeout=20,
    )

    assert result.returncode == 0, result.stderr
    receipt = json.loads(result.stdout.strip().splitlines()[-1])
    assert receipt["captureProvenance"] == "legacy-fastmcp-introspection-v1"
    assert receipt["capabilityMetadata"] == "deterministically-derived-from-name-and-description"
    assert receipt["toolCount"] == 2
    assert [tool["name"] for tool in receipt["tools"]] == [
        "repository_issue_list",
        "workspace_prepare",
    ]
    assert receipt["tools"][0]["effect"] == "read"
    assert receipt["tools"][1]["effect"] == "workspace-write"
    assert {"repository", "ci"} <= set(receipt["tools"][0]["capabilities"])
    assert "repository" in receipt["tools"][1]["capabilities"]
    assert len(receipt["registrySnapshotSha256"]) == 64


def _runtime_local_module_closure(entry_module: str) -> set[str]:
    pending = [entry_module]
    discovered: set[str] = set()
    while pending:
        module = pending.pop()
        if module in discovered:
            continue
        module_path = ROOT / f"{module}.py"
        assert module_path.is_file(), module_path
        discovered.add(module)
        tree = ast.parse(module_path.read_text("utf-8"))
        candidates: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                candidates.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                candidates.add(node.module.split(".", 1)[0])
        pending.extend(
            candidate
            for candidate in candidates
            if candidate not in discovered and (ROOT / f"{candidate}.py").is_file()
        )
    return discovered


def test_runtime_local_modules_are_packaged_and_installed() -> None:
    local_modules = _runtime_local_module_closure("launcher")
    dockerfile = (ROOT / "Dockerfile").read_text("utf-8")
    installer = (ROOT / "deploy" / "install-on-vps.sh").read_text("utf-8")

    assert "github_issue_contracts" in local_modules
    for module in sorted(local_modules):
        filename = f"{module}.py"
        assert filename in dockerfile, f"runtime import is missing from Docker image: {filename}"
        assert filename in installer, f"runtime import is missing from VPS install copy set: {filename}"


def test_desktop_worker_module_is_installed_in_control_plane_and_broker() -> None:
    installer = (ROOT / "deploy" / "install-on-vps.sh").read_text("utf-8")
    runtime_copy_loop = installer.split('INSTALL_STAGE="copy_control_plane_files"', 1)[1].split("\ndone", 1)[0]
    broker_copy_loop = installer.split("for file in broker.py", 1)[1].split("\ndone", 1)[0]

    assert "desktop_worker.py" in runtime_copy_loop
    assert "desktop_worker.py" in broker_copy_loop


def test_aurion_operator_module_is_packaged_for_the_runtime_import_contract() -> None:
    installer = (ROOT / "deploy" / "install-on-vps.sh").read_text("utf-8")
    dockerfile = (ROOT / "Dockerfile").read_text("utf-8")
    runtime_copy_loop = installer.split('INSTALL_STAGE="copy_control_plane_files"', 1)[1].split("\ndone", 1)[0]
    broker_copy_loop = installer.split("for file in broker.py", 1)[1].split("\ndone", 1)[0]

    assert "aurion_operator.py" in dockerfile
    assert "aurion_operator.py" in runtime_copy_loop
    assert "aurion_operator.py" in broker_copy_loop
    assert "import aurion_operator" in installer
    assert "aurion_operator.AurionOperatorRuntime is not None" in installer


def test_aurion_admin_mcp_lane_module_is_packaged_for_the_runtime_import_contract() -> None:
    installer = (ROOT / "deploy" / "install-on-vps.sh").read_text("utf-8")
    dockerfile = (ROOT / "Dockerfile").read_text("utf-8")
    runtime_copy_loop = installer.split('INSTALL_STAGE="copy_control_plane_files"', 1)[1].split("\ndone", 1)[0]
    broker_copy_loop = installer.split("for file in broker.py", 1)[1].split("\ndone", 1)[0]

    assert "aurion_admin_mcp_lane.py" in dockerfile
    assert "aurion_admin_mcp_lane.py" in runtime_copy_loop
    assert "aurion_admin_mcp_lane.py" in broker_copy_loop
    assert "SOVEREIGN_MCP_ENABLE_AURION_ADMIN_MCP" in installer


def test_runtime_import_contract_failure_is_bounded_and_phase_diagnostic() -> None:
    installer = (ROOT / "deploy" / "install-on-vps.sh").read_text("utf-8")

    assert 'INSTALL_STAGE="verify_runtime_import_contracts"' in installer
    assert 'CORE_IMPORT_LOG="$(mktemp)"' in installer
    assert 'CORE_IMPORT_SHA256="$(sha256sum "$CORE_IMPORT_LOG"' in installer
    assert '>"$CORE_IMPORT_LOG" 2>&1' in installer
    assert 'rm -f "$CORE_IMPORT_LOG"' in installer
    assert 'runtime import contract failed phase=launcher_bootstrap output_sha256=$CORE_IMPORT_SHA256' in installer
    assert 'runtime import contract failed phase=repository_determinism output_sha256=$CORE_IMPORT_SHA256' in installer
    assert 'runtime import contract failed phase=governance_surface output_sha256=$CORE_IMPORT_SHA256' in installer
    assert 'runtime import contract failed phase=server_surface output_sha256=$CORE_IMPORT_SHA256' in installer
    assert 'runtime import contract failed phase=runtime_types output_sha256=$CORE_IMPORT_SHA256' in installer
    assert 'runtime import contract failed phase=broker_status output_sha256=$CORE_IMPORT_SHA256' in installer
    assert 'runtime import contract failed phase=unisolated_core_contract output_sha256=$CORE_IMPORT_SHA256' in installer
    assert 'runtime import contract failed phase=neuro_imports' not in installer
    assert 'Neuro import-only preflight was non-terminal; authoritative isolated Neuro canary follows.' in installer
    assert 'INSTALL_STAGE="verify_isolated_neuro_runtime_canary"' in installer
    assert 'NEURO_DEPLOYMENT_CANARY_FAILED' in installer
    assert '"errorDetails": _safe_canary_exception_details(error_name, error)' in installer
    assert 'contract_status.{label}:{contract_status_summary(status)}' in installer
    assert 'return {"message": text_value}' in installer
    assert 'message = details.get("message")' in installer
    assert 'parts.append(f"message={message_value}")' in installer
    assert '"stateInitializedByThisCall": data.get("stateInitializedByThisCall")' in installer
    assert 'isolated neuro runtime canary failed: $CANARY_DIAGNOSTIC' in installer
    assert 'launcher.OPERATING_PROFILE_ENFORCEMENT.enforcedToolCount + len(operating_profile.sovereign_operating_profile_status().invariants["standingOwnerSessionTools"]) == launcher.OPERATING_PROFILE_ENFORCEMENT.mutableToolCount' in installer
    assert 'assert callable(server.aurion_account_role_apply)' in installer
    assert 'assert status.get("status") == "BROKER_READY"' in installer


def test_mcp_ci_runs_neuro_import_contract_inside_built_image() -> None:
    workflow = (
        ROOT.parents[1] / ".github" / "workflows" / "sovereign-chatgpt-mcp.yml"
    ).read_text("utf-8")

    assert '--entrypoint /opt/venv/bin/python' in workflow
    assert '"sovereign-chatgpt-mcp:${SOVEREIGN_SOURCE_REVISION}" - <<\'PY\'' in workflow
    assert 'PACKAGED_NEURO_IMPORTS_VERIFIED' in workflow
    assert 'PACKAGED_NEURO_IMPORT_FAILED' in workflow
    assert '"neuro_architecture_contract"' in workflow
    assert '"neuromorphic_runtime"' in workflow
    assert '"foundation_runtime"' in workflow
    assert '"neuro_teaching_tools"' in workflow
    assert '"secretValuesReturned": False' in workflow


def test_installer_assigns_workspace_to_container_user_and_probes_write_access() -> None:
    script = (ROOT / "deploy" / "install-on-vps.sh").read_text("utf-8")

    assert 'MCP_UID="10001"' in script
    assert 'MCP_GID="10001"' in script
    assert 'install -d -m 0770 -o "$MCP_UID" -g "$MCP_GID" "$WORKSPACE_DIR"' in script
    assert 'chown -R "$MCP_UID:$MCP_GID" "$WORKSPACE_DIR"' in script
    assert 'OWNER_INPUT_HOST_ROOT="/opt/sovereign-owner-managed"' in script
    assert 'mkdir -p "$OWNER_INPUT_HOST_ROOT"' in script
    assert 'chmod 0700 "$OWNER_INPUT_HOST_ROOT"' in script
    assert '[[ -w "$OWNER_INPUT_HOST_ROOT" && -x "$OWNER_INPUT_HOST_ROOT" ]]' in script
    assert 'BACKEND_WORKSPACE_HOST_ROOT="/opt/sovereign-agent-workspaces"' in script
    assert 'BACKEND_WORKSPACE_UID="10001"' in script
    assert 'BACKEND_WORKSPACE_GID="10001"' in script
    assert 'install -d -m 0770 -o "$BACKEND_WORKSPACE_UID" -g "$BACKEND_WORKSPACE_GID" "$BACKEND_WORKSPACE_HOST_ROOT"' in script
    assert 'chown "$BACKEND_WORKSPACE_UID:$BACKEND_WORKSPACE_GID" "$BACKEND_WORKSPACE_HOST_ROOT"' in script
    assert 'chmod 0770 "$BACKEND_WORKSPACE_HOST_ROOT"' in script
    assert '[[ -w "$BACKEND_WORKSPACE_HOST_ROOT" && -x "$BACKEND_WORKSPACE_HOST_ROOT" ]]' in script
    assert '.permission-probe' in script


def test_patchmon_agent_paths_are_prepared_under_managed_root_before_worker_start() -> None:
    script = (ROOT / "deploy" / "install-on-vps.sh").read_text("utf-8")
    worker_service = (ROOT / "deploy" / "sovereign-chatgpt-command-worker.service").read_text("utf-8")

    assert 'PATCHMON_AGENT_ROOT="/opt/patchmon-sovereign/agent"' in script
    assert 'PATCHMON_AGENT_BIN_TARGET="$PATCHMON_AGENT_ROOT/bin/patchmon-agent"' in script
    assert 'PATCHMON_AGENT_CONFIG_TARGET="$PATCHMON_AGENT_ROOT/etc"' in script
    assert 'PATCHMON_AGENT_UNIT_TARGET="$PATCHMON_AGENT_ROOT/systemd/patchmon-agent.service"' in script
    assert 'prepare_patchmon_agent_sandbox_paths()' in script
    assert 'ln -s "$PATCHMON_AGENT_BIN_TARGET" "$PATCHMON_AGENT_BIN_LINK"' in script
    assert 'ln -s "$PATCHMON_AGENT_CONFIG_TARGET" "$PATCHMON_AGENT_CONFIG_LINK"' in script
    assert 'ln -s "$PATCHMON_AGENT_UNIT_TARGET" "$PATCHMON_AGENT_UNIT_LINK"' in script
    assert 'INSTALL_STAGE="prepare_patchmon_agent_sandbox_paths"' in script
    assert '/opt/sovereign-bytebase' in script
    assert '/opt/sovereign-metamcp' in script
    managed_root_line = next(
        line for line in script.splitlines() if line.startswith("for MANAGED_COMPOSE_ROOT in ")
    )
    assert '/opt/sovereign-bytebase' in managed_root_line
    assert '/opt/sovereign-metamcp' in managed_root_line
    assert '/opt/sovereign-it-tools' in managed_root_line
    template_root_line = next(
        line for line in script.splitlines() if line.startswith('install -d -m 0750 "$INSTALL_ROOT"')
    )
    assert '"$IT_TOOLS_TEMPLATE_DIR"' in template_root_line
    assert script.index('for MANAGED_COMPOSE_ROOT in ') < script.index('systemctl enable --now sovereign-chatgpt-command-worker.service')
    assert script.index('prepare_patchmon_agent_sandbox_paths\n') < script.index('systemctl enable --now sovereign-chatgpt-command-worker.service')
    assert '/opt/patchmon-sovereign' in worker_service
    assert '/etc/systemd/system/multi-user.target.wants' in worker_service
    assert '-/usr/local/bin/patchmon-agent' not in worker_service
    assert '-/etc/patchmon' not in worker_service
    assert '-/etc/systemd/system/patchmon-agent.service' not in worker_service


def test_private_broker_admin_mode_is_installed_and_receives_its_switches() -> None:
    script = (ROOT / "deploy" / "install-on-vps.sh").read_text("utf-8")
    service = (ROOT / "deploy" / "sovereign-chatgpt-broker.service").read_text("utf-8")
    worker_service = (ROOT / "deploy" / "sovereign-chatgpt-command-worker.service").read_text("utf-8")
    n8n_runtime = (ROOT / "n8n_workflow_runtime.py").read_text("utf-8")
    broker_copy_loop = script.split("for file in broker.py", 1)[1].split("\ndone", 1)[0]

    assert 'install_managed_control_plane_file 0640 "$SOURCE_DIR/$file" "$BROKER_DIR/$file" "broker/$file"' in broker_copy_loop
    assert "admin_mode.py" in broker_copy_loop
    assert "browserless_reader.py" in broker_copy_loop
    assert "github_admin.py" in broker_copy_loop
    assert "github_installation_auth.py" in broker_copy_loop
    assert 'BROKER_GOVERNANCE_MODE="$BROKER_DIR/sovereign-governance-mode.json"' in script
    assert 'versioned governance mode is missing' in script
    assert 'install_managed_control_plane_file 0640 "$SOURCE_DIR/config/sovereign-governance-mode.json" "$BROKER_GOVERNANCE_MODE" "broker/sovereign-governance-mode.json"' in script
    assert 'installed broker governance mode does not match the exact source revision' in script
    assert 'SOVEREIGN_MCP_GOVERNANCE_MODE_PATH=%s' in script
    assert "SOVEREIGN_MCP_ENABLE_ADMIN_SQL" in script
    assert "SOVEREIGN_MCP_ENABLE_MAIN_PUSH" in script
    assert "SOVEREIGN_MCP_ENABLE_PR_MERGE" in script
    assert "SOVEREIGN_MCP_ENABLE_WORKFLOW_CONTROL" in script
    assert "SOVEREIGN_MCP_ENABLE_COMPOSE_WRITE" in script
    assert "SOVEREIGN_MCP_ENABLE_PATCHMON_PATCH_WRITE" in script
    assert "PATCHMON_MCP_ADMIN_TOKEN_FILE=/opt/patchmon-sovereign/mcp-admin.jwt" in script
    assert "SOVEREIGN_MCP_PRIVATE_OWNER_MODE" in script
    assert 'PRIVATE_OWNER_MODE="1"' in script
    assert 'set_value "$MANAGED_ENV" "$OWNER_CAPABILITY" "1"' in script
    assert 'MANAGED_ENV="$INSTALL_ROOT/runtime.env"' in script
    assert 'BACKEND_MANAGED_ENV="$INSTALL_ROOT/backend-runtime.env"' in script
    assert "SOVEREIGN_MCP_ALLOW_MERGE_WITHOUT_CHECKS" in script
    assert "SOVEREIGN_MCP_ALLOW_DESTRUCTIVE_MIGRATIONS" in script
    assert "SOVEREIGN_MCP_ALLOWED_WORKFLOWS" in script
    assert "e2e-testing.yml" in script
    assert "sovereign-backend-image.yml" in script
    assert "SOVEREIGN_MCP_ALLOWED_CONTAINERS" in script
    assert "gpt-browserless" in script
    assert 'remove_csv_values "$MANAGED_ENV" SOVEREIGN_MCP_ALLOWED_CONTAINERS "sovereign-litellm-litellm-1,sovereign-litellm-db-1,sovereign-freellmpool,sovereign-omniroute"' in script
    required_container_line = next(
        line for line in script.splitlines() if line.startswith("for REQUIRED_CONTAINER in ")
    )
    assert "sovereign-litellm-litellm-1" not in required_container_line
    assert "sovereign-litellm-db-1" not in required_container_line
    assert "code-server-46bq-code-server-1" in script
    assert "pgbackweb-wq5r-pgbackweb-1" in script
    assert "pgbackweb-wq5r-db-1" in script
    assert "patchmon-sovereign-server-1" in script
    assert "patchmon-sovereign-database-1" in script
    assert "patchmon-sovereign-redis-1" in script
    assert "patchmon-sovereign-guacd-1" in script
    assert "sovereign-freellmapi" in required_container_line
    assert "sovereign-it-tools" in required_container_line
    assert "sovereign-omniroute" not in required_container_line
    assert "sovereign-freellmpool" not in required_container_line
    assert "GITHUB_TOKEN" in script
    assert "ReadWritePaths=/run/sovereign-chatgpt-broker /opt/sovereign-chatgpt-tools/workspaces" in service
    assert 'DEFAULT_LOCK_ROOT = Path("/run/sovereign-chatgpt-broker/n8n-workflows")' in n8n_runtime
    assert '/run/lock/sovereign-n8n-workflows' not in n8n_runtime
    assert "RuntimeDirectoryPreserve=yes" in service
    assert "command_worker.py" in broker_copy_loop
    assert 'install_managed_control_plane_file 0644 "$SOURCE_DIR/deploy/sovereign-chatgpt-command-worker.service" "$COMMAND_WORKER_SERVICE" "systemd/sovereign-chatgpt-command-worker.service"' in script
    assert 'systemctl enable --now sovereign-chatgpt-command-worker.service' in script
    assert 'SOVEREIGN_MCP_COMMAND_QUEUE=' in script
    assert 'ExecStart=/usr/bin/python3 /opt/sovereign-chatgpt-tools/broker/command_worker.py' in worker_service
    assert 'ReadWritePaths=/opt/sovereign-chatgpt-tools/command-queue' in worker_service
    assert '/opt/sovereign-chatgpt-tools/runtime-evidence' in worker_service
    assert 'RUNTIME_EVIDENCE_DIR="$INSTALL_ROOT/runtime-evidence"' in script
    assert 'install -d -m 0700 -o root -g root "$RUNTIME_EVIDENCE_DIR"' in script
    assert 'runtime evidence root is not writable and searchable' in script
    assert '/opt/sovereign-owner-managed' in worker_service
    assert '/opt/sovereign-agent-workspaces' in worker_service
    assert '/opt/sovereign-litellm' not in worker_service
    assert '/opt/sovereign-backend' in worker_service
    assert '/opt/gpt-tools' in worker_service
    assert '/opt/code-server-46bq' in worker_service
    assert '/opt/pgbackweb-wq5r' in worker_service
    assert '/opt/patchmon-sovereign' in worker_service
    assert '/opt/milvus-sovereign' in worker_service
    assert '/opt/sovereign-freellmapi' in worker_service
    assert '/opt/sovereign-it-tools' in worker_service
    assert '/opt/sovereign-omniroute' not in worker_service
    assert '/opt/sovereign-freellmpool' not in worker_service
    assert 'install -m 0640 "$SOURCE_DIR/litellm_stack.py" "$BROKER_DIR/litellm_stack.py"' not in script
    assert 'remove_managed_legacy_file "$BROKER_DIR/litellm_stack.py" "broker/litellm_stack.py"' in script
    assert 'rm -f "$BROKER_DIR/litellm_stack.py"' not in script
    assert "managed_compose.py" in broker_copy_loop
    assert "n8n_workflow_runtime.py" in broker_copy_loop
    assert "patchmon_operator.py" in broker_copy_loop
    assert 'install -m 0640 "$LITELLM_TEMPLATE_SOURCE/' not in script
    assert 'remove_managed_legacy_file "$COMPOSE_TEMPLATE_ROOT/sovereign-litellm/docker-compose.yml" "templates/sovereign-litellm/docker-compose.yml"' in script
    assert 'rm -f "$COMPOSE_TEMPLATE_ROOT/sovereign-litellm/docker-compose.yml"' not in script
    assert 'remove_value "$BACKEND_MANAGED_ENV" LITELLM_BASE_URL' in script
    assert 'remove_value "$BACKEND_MANAGED_ENV" LITELLM_MASTER_KEY_FILE' in script
    assert 'templates/pgbackweb-wq5r' in script
    assert 'templates/patchmon-sovereign' in script
    assert 'templates/milvus-sovereign' in script
    assert 'templates/sovereign-freellmapi' in script
    assert 'templates/sovereign-it-tools' in script
    assert 'IT_TOOLS_TEMPLATE_SOURCE="$SOURCE_DIR/templates/sovereign-it-tools"' in script
    assert 'install_managed_control_plane_file 0640 "$IT_TOOLS_TEMPLATE_SOURCE/docker-compose.yml" "$IT_TOOLS_TEMPLATE_DIR/docker-compose.yml" "templates/sovereign-it-tools/docker-compose.yml"' in script
    assert 'remove_managed_legacy_file "$COMPOSE_TEMPLATE_ROOT/sovereign-omniroute/docker-compose.yml" "templates/sovereign-omniroute/docker-compose.yml"' in script
    assert 'remove_managed_legacy_directory "$COMPOSE_TEMPLATE_ROOT/sovereign-omniroute" "templates/sovereign-omniroute"' in script
    assert 'install_managed_control_plane_file 0640 "$PGBACKWEB_TEMPLATE_SOURCE/docker-compose.yml" "$PGBACKWEB_TEMPLATE_DIR/docker-compose.yml" "templates/pgbackweb-wq5r/docker-compose.yml"' in script
    assert 'install_managed_control_plane_file 0640 "$PATCHMON_TEMPLATE_SOURCE/docker-compose.yml" "$PATCHMON_TEMPLATE_DIR/docker-compose.yml" "templates/patchmon-sovereign/docker-compose.yml"' in script
    assert 'install_managed_control_plane_file 0640 "$MILVUS_TEMPLATE_SOURCE/docker-compose.yml" "$MILVUS_TEMPLATE_DIR/docker-compose.yml" "templates/milvus-sovereign/docker-compose.yml"' in script
    assert 'install_managed_control_plane_file 0640 "$FREELLMAPI_TEMPLATE_SOURCE/docker-compose.yml" "$FREELLMAPI_TEMPLATE_DIR/docker-compose.yml" "templates/sovereign-freellmapi/docker-compose.yml"' in script
    managed_stacks_line = next(
        line for line in script.splitlines() if '"managed_compose_stacks"' in line
    )
    assert '"pgbackweb-wq5r"' in managed_stacks_line
    assert '"patchmon-sovereign"' in managed_stacks_line
    assert '"milvus-sovereign"' in managed_stacks_line
    assert '"sovereign-freellmapi"' in managed_stacks_line
    assert '"sovereign-it-tools"' in managed_stacks_line
    assert '"sovereign-omniroute"' not in managed_stacks_line
    assert 'SOVEREIGN_FREELLMAPI_UNIFIED_KEY_FILE' in script
    assert 'remove_value "$BACKEND_MANAGED_ENV" SOVEREIGN_FREELLMPOOL_PROXY_KEY_FILE' in script
    assert 'set_value "$BACKEND_MANAGED_ENV" SOVEREIGN_FREELLMPOOL_PROXY_KEY_FILE' not in script
    assert '/opt/secure' in worker_service.split('ReadOnlyPaths=', 1)[1].splitlines()[0]


def test_android_hardening_runtime_uses_lightweight_orchestrator_image() -> None:
    installer = (ROOT / "deploy" / "install-on-vps.sh").read_text("utf-8")
    compose = (ROOT / "docker-compose.yml").read_text("utf-8")
    dockerfile = (ROOT / "Dockerfile").read_text("utf-8")
    requirements = (ROOT / "requirements.txt").read_text("utf-8")
    launcher = (ROOT / "launcher.py").read_text("utf-8")
    runtime_source = (ROOT / "runtime.py").read_text("utf-8")

    assert 'android_hardening.py' in installer
    assert 'document_pipeline.py' in installer
    assert 'tool_extensions.py' in installer
    assert 'repository_skill_tools.py' in installer
    assert 'proven_learning_tools.py' in installer
    assert 'skill_supply_chain_tools.py' in installer
    assert 'deterministic_contract.py' in installer
    assert 'deterministic_architecture_tools.py' in installer
    assert 'database_evidence_tools.py' in installer
    assert 'enterprise_backend_tools.py' in installer
    assert 'openai_project_access_tools.py' in installer
    assert 'continuity.py' in installer
    assert 'validate_continuity.py' in installer
    assert 'operating_profile.py' in installer
    assert 'operational_governance_tools.py' in installer
    assert 'operational_assurance_tools.py' in installer
    assert 'output_contracts.py' in installer
    assert 'toolchain_composition.py' in installer
    assert 'skills/sovereign-operational-governance/SKILL.md' in installer
    assert '/app/skills/sovereign-operational-governance/SKILL.md' in installer
    assert 'skills/sovereign-operational-assurance/SKILL.md' in installer
    assert '/app/skills/sovereign-operational-assurance/SKILL.md' in installer
    assert 'skills/sovereign-mcp-optimal-operation/SKILL.md' in installer
    assert '/app/skills/sovereign-mcp-optimal-operation/SKILL.md' in installer
    assert 'config/sovereign-mcp-operating-profile.json' in installer
    assert '/app/config/sovereign-mcp-operating-profile.json' in installer
    assert 'config/sovereign-continuity-policy.json' in installer
    assert '/app/config/sovereign-continuity-policy.json' in installer
    assert 'continuity-data/CONTEXT.md' in installer
    assert '/app/continuity-data/CONTEXT.md' in installer
    assert 'continuity-data/LEDGER.jsonl' in installer
    assert '/app/continuity-data/LEDGER.jsonl' in installer
    assert 'patchmon_operator.py' in installer
    assert 'launcher.py' in installer
    assert 'ANDROID_SDK_DIR="/opt/android-sdk"' in installer
    assert 'install -d -m 0755 "$ANDROID_SDK_DIR"' in installer
    assert '/opt/android-sdk:/opt/android-sdk:ro' in compose
    assert 'ANDROID_SDK_ROOT: /opt/android-sdk' in compose
    assert 'openjdk-17-jdk-headless' not in dockerfile
    assert 'SOVEREIGN_ANDROID_NATIVE_BUILD_MODE=github_actions' in dockerfile
    assert 'android_hardening.py' in dockerfile
    assert 'document_pipeline.py' in dockerfile
    assert 'patchmon_operator.py' in dockerfile
    assert 'tool_extensions.py' in dockerfile
    assert 'repository_skill_tools.py' in dockerfile
    assert 'proven_learning_tools.py' in dockerfile
    assert 'skill_supply_chain_tools.py' in dockerfile
    assert 'deterministic_contract.py' in dockerfile
    assert 'deterministic_architecture_tools.py' in dockerfile
    assert 'database_evidence_tools.py' in dockerfile
    assert 'enterprise_backend_tools.py' in dockerfile
    assert 'continuity.py' in dockerfile
    assert 'validate_continuity.py' in dockerfile
    assert 'operating_profile.py' in dockerfile
    assert 'operational_governance_tools.py' in dockerfile
    assert 'operational_assurance_tools.py' in dockerfile
    assert 'output_contracts.py' in dockerfile
    assert 'toolchain_composition.py' in dockerfile
    assert 'COPY config /app/config' in dockerfile
    assert 'COPY continuity-data /app/continuity-data' in dockerfile
    assert 'COPY skills /app/skills' in dockerfile
    assert (ROOT / 'config' / 'sovereign-mcp-operating-profile.json').is_file()
    assert (ROOT / 'config' / 'sovereign-continuity-policy.json').is_file()
    assert (ROOT / 'continuity-data' / 'CONTEXT.md').is_file()
    assert (ROOT / 'continuity-data' / 'LEDGER.jsonl').is_file()
    assert (ROOT / 'skills' / 'sovereign-mcp-optimal-operation' / 'SKILL.md').is_file()
    assert (ROOT / 'skills' / 'sovereign-operational-governance' / 'SKILL.md').is_file()
    assert (ROOT / 'skills' / 'sovereign-operational-assurance' / 'SKILL.md').is_file()
    assert 'PyYAML==6.0.3' in requirements
    assert 'openai_project_access_tools.py' in dockerfile
    assert 'launcher.py' in dockerfile
    assert 'import repository_skill_tools' in launcher
    assert 'import proven_learning_tools' in launcher
    assert 'repository_skill_tools.register(server.mcp, server.runtime, server.database)' in launcher
    assert 'proven_learning_tools.register(server.mcp, server.runtime, server.owner_input)' in launcher
    assert 'import skill_supply_chain_tools' in launcher
    assert 'skill_supply_chain_tools.register(server.mcp, server.runtime)' in launcher
    assert 'import deterministic_architecture_tools' in launcher
    assert 'deterministic_architecture_tools.register(server.mcp, server.runtime)' in launcher
    assert 'import database_evidence_tools' in launcher
    assert 'database_evidence_tools.register(server.mcp, server.runtime, server.database, server.broker)' in launcher
    assert 'import enterprise_backend_tools' in launcher
    assert 'enterprise_backend_tools.register(server.mcp, server.runtime, server.broker)' in launcher
    assert 'import openai_project_access_tools' in launcher
    assert 'openai_project_access_tools.register(server.mcp, server.broker, server.controller_runtime)' in launcher
    assert 'import continuity' in launcher
    assert 'continuity.register(server.mcp)' in launcher
    assert 'import operating_profile' in launcher
    assert 'operating_profile.register(server.mcp)' in launcher
    assert 'operating_profile.install_enforcement(server.mcp)' in launcher
    assert 'import operational_governance_tools' in launcher
    assert 'operational_governance_tools.register(server.mcp, server.runtime, server.database, server.broker)' in launcher
    assert 'import operational_assurance_tools' in launcher
    assert 'operational_assurance_tools.register(server.mcp, server.runtime, server.database, server.broker)' in launcher
    assert 'import output_contracts' in launcher
    assert 'import toolchain_composition' in launcher
    assert 'toolchain_composition.register(server.mcp)' in launcher
    assert 'output_contracts.install_output_contracts(server.mcp)' in launcher
    assert 'CMD ["python", "launcher.py"]' in dockerfile
    assert '["git", "status", "--porcelain", "--untracked-files=all"]' in runtime_source
    assert 'docker exec sovereign-chatgpt-mcp java -version' not in installer
    assert 'docker compose build' not in installer
    assert 'docker pull "$MCP_TAGGED_IMAGE"' in installer
    assert 'org.opencontainers.image.revision' in installer
    assert 'SOVEREIGN_MCP_EXPECTED_REVISION' in installer
    assert 'set_value "$MANAGED_ENV" SOVEREIGN_MCP_IMAGE "$MCP_IMAGE_DIGEST"' in installer
    assert 'export SOVEREIGN_MCP_IMAGE="$MCP_IMAGE_DIGEST"' in installer
    assert 'resolve_running_mcp_image_digest' in installer
    assert 'PREVIOUS_MCP_IMAGE_DIGEST' in installer
    assert 'INSTALL_STAGE="ensure_recovery_image_digest"' in installer
    assert 'the running MCP container has no immutable GHCR digest' in installer
    assert 'image: ${SOVEREIGN_MCP_IMAGE:' in compose
    assert '/opt/sovereign-chatgpt-tools/runtime.env' in compose
    assert 'build:' not in compose
    assert 'docker compose up -d --no-build --force-recreate --remove-orphans' in installer
    assert 'MCP container did not pass protocol health' in installer
    assert 'mcp_protocol_health.py --url http://127.0.0.1:8090/mcp' in installer
    assert 'broker_rpc_ready()' in installer
    assert 'wait_for_broker_ready()' in installer
    assert '"action": "broker_health"' in installer
    assert 'host broker socket exists but the broker RPC did not become ready' in installer
    assert 'host broker socket disappeared after MCP recreation' in installer
    assert 'broker socket is not visible inside the recreated MCP container' in installer
    assert 'status=server.broker.status()' in installer
    assert '"broker_rpc_ready":true' in installer
    assert '"host_command_worker_active":true' in installer
    assert '"inbound_mutation_forbidden":true' in installer
    assert 'host_worker_canary' in installer
    assert 'docker exec -i sovereign-chatgpt-mcp python -' in installer
    assert 'INSTALL_STAGE="verify_broker_socket_visibility"' in installer
    assert 'INSTALL_STAGE="verify_inbound_mutation_boundary"' in installer
    assert 'INSTALL_STAGE="verify_runtime_import_contracts"' in installer
    assert 'callable(repository_skill_tools.repository_knowledge_surface_scan)' in installer
    assert 'callable(repository_skill_tools.repository_release_hunt_manifest)' in installer
    assert 'callable(repository_skill_tools.repository_architecture_snapshot)' in installer
    assert 'callable(repository_skill_tools.repository_architecture_drift_report)' in installer
    assert 'callable(repository_skill_tools.repository_architecture_runtime_drift_evidence)' in installer
    assert 'callable(repository_skill_tools.repository_mirror_diff_report)' in installer
    assert 'callable(repository_skill_tools.repository_endpoint_reference)' in installer
    assert 'callable(skill_supply_chain_tools.skill_supply_chain_inventory)' in installer
    assert 'callable(skill_supply_chain_tools.template_generation_plan)' in installer
    assert 'deterministic_contract.KAPPA_SCALE == 1000000' in installer
    assert 'callable(deterministic_architecture_tools.deterministic_tool_inventory)' in installer
    assert 'callable(deterministic_architecture_tools.deterministic_replay_verify)' in installer
    assert 'callable(deterministic_architecture_tools.deterministic_transformation_plan)' in installer
    assert 'callable(database_evidence_tools.database_evidence_skill_inventory)' in installer
    assert 'callable(database_evidence_tools.postgres_evidence_read)' in installer
    assert 'callable(database_evidence_tools.postgres_evidence_migration_preview)' in installer
    assert 'callable(database_evidence_tools.database_evidence_receipt_verify)' in installer
    assert 'callable(enterprise_backend_tools.backend_engineering_tool_inventory)' in installer
    assert 'callable(enterprise_backend_tools.backend_architecture_assess)' in installer
    assert 'callable(enterprise_backend_tools.backend_stack_select)' in installer
    assert 'callable(enterprise_backend_tools.backend_delivery_plan)' in installer
    assert 'callable(enterprise_backend_tools.backend_api_security_plan)' in installer
    assert 'callable(enterprise_backend_tools.repository_revision_resolve)' in installer
    assert 'callable(openai_project_access_tools.openai_project_access_plan)' in installer
    assert 'callable(openai_project_access_tools.openai_project_access_runtime_evidence)' in installer
    assert 'callable(operating_profile.sovereign_operating_profile_status)' in installer
    assert 'callable(operating_profile.sovereign_mission_preflight)' in installer
    assert 'profile_status.status == "OPERATING_PROFILE_ENFORCED"' in installer
    assert 'operating_profile_report.enforcedToolCount + len(operating_profile.sovereign_operating_profile_status().invariants["standingOwnerSessionTools"]) == operating_profile_report.mutableToolCount' in installer
    assert 'callable(operational_governance_tools.operational_skill_inventory)' in installer
    assert 'callable(operational_governance_tools.tool_recommend_for_mission)' in installer
    assert 'callable(operational_governance_tools.mcp_registry_snapshot_verify)' in installer
    assert 'callable(operational_governance_tools.evidence_graph_build)' in installer
    assert 'callable(operational_governance_tools.runtime_runbook_generate)' in installer
    assert 'callable(operational_governance_tools.compliance_evidence_export)' in installer
    assert 'callable(operational_assurance_tools.operational_assurance_skill_inventory)' in installer
    assert 'callable(operational_assurance_tools.vps_capacity_resource_pressure_assess)' in installer
    assert 'callable(operational_assurance_tools.runtime_dependency_health_matrix)' in installer
    assert 'callable(operational_assurance_tools.data_integrity_invariant_audit)' in installer
    assert 'callable(operational_assurance_tools.mcp_schema_compatibility_audit)' in installer
    assert 'callable(operational_assurance_tools.secret_literal_triage)' in installer
    assert 'callable(operational_assurance_tools.authentication_chaos_negative_test_assess)' in installer
    assert 'output_contracts.ToolOutputEnvelope is not None' in installer
    assert 'callable(toolchain_composition.mcp_toolchain_compile)' in installer
    assert 'callable(toolchain_composition.mcp_toolchain_validate)' in installer
    assert 'callable(toolchain_composition.mcp_toolchain_next_step)' in installer
    assert 'all(getattr(tool, "output_schema", None)' in installer
    assert 'assurance=operational_assurance_tools.operational_assurance_skill_inventory()' in installer
    assert 'registry=operational_governance_tools.mcp_tool_contract_registry(include_schemas=False)' in installer
    assert '"database_evidence_tools":true' in installer
    assert '"enterprise_backend_tools":true' in installer
    assert '"operational_governance_tools":true' in installer
    assert '"operational_assurance_tools":true' in installer
    assert '"operating_profile_enforced":true' in installer
    assert '"continuity_enforced":true' not in installer
    assert '"continuity_advisory":true' in installer
    assert '"repository_revision_resolver":true' in installer
    assert '"workspace_pr_head_sync_available":true' in installer
    assert '"github_app_repository_canary":true' in installer
    assert '"persistent_github_token_present":false' in installer
    assert 'GITHUB_APP_REPOSITORY_CANARY_VERIFIED' in installer
    assert 'callable(server.repository_sync_workspace_to_pr_head)' in installer
    assert 'callable(server.postgres_schema_inventory)' in installer
    assert 'callable(server.controller_run_external_event)' in installer
    assert 'INSTALL_STAGE="verify_host_worker_canary"' in installer
    assert 'HOST_COMMAND_OUTCOME_UNCERTAIN_AFTER_WORKER_RESTART' in installer
    assert 'HOST_COMMAND_QUEUE_TIMEOUT_BEFORE_CLAIM' in installer
    assert 'for _attempt in range(5):' in installer
    assert 'worker.get("execution_origin") == "host_worker"' in installer
    assert 'host worker canary returned a non-transient failure' in installer
    assert 'host worker canary remained transiently unavailable' in installer
    assert 'INSTALL_STAGE="verify_mcp_protocol_handshake"' in installer
    assert 'INSTALL_STAGE="verify_android_native_boundary"' in installer
    assert 'INSTALL_STAGE="verify_workspace_write_boundary"' in installer
    assert 'sovereign_cognitive_widget.WIDGET_MANIFEST.get("agentCount") == 8' not in installer
    assert '/opt/sovereign-chatgpt-tools/command-queue:/opt/sovereign-chatgpt-tools/command-queue' in compose
    assert 'command_contract.py command_queue.py desktop_worker.py broker_client.py' in dockerfile
    assert '"running no-health"' not in installer


def test_historical_pr_992_review_resolver_is_isolated_from_active_ci() -> None:
    workflow = (
        ROOT.parents[1] / ".github" / "workflows" / "sovereign-chatgpt-mcp.yml"
    ).read_text("utf-8")

    job_start = workflow.index("  resolve-pr-992-review-thread:")
    next_job = workflow.index("\n  verify-github-knowledge:", job_start)
    resolver = workflow[job_start:next_job]

    assert "name: Resolve repaired PR 992 review thread" in resolver
    assert "github.event_name == 'workflow_dispatch'" in resolver
    assert "github.ref == 'refs/heads/sovereign/chatgpt/1784927172-issue-873-github-knowledge-workflow-cana-a97c4d'" in resolver
    assert "github.event_name == 'pull_request'" not in resolver
    assert "github.event_name == 'push'" not in resolver
    assert "pull_request:" not in resolver
    assert "push:" not in resolver


def test_automatic_main_push_never_uses_public_runner_ssh_deployment() -> None:
    workflow = (
        ROOT.parents[1] / ".github" / "workflows" / "sovereign-chatgpt-mcp.yml"
    ).read_text("utf-8")

    assert "deploy_vps_via_public_ssh:" in workflow
    assert "default: false" in workflow

    deploy_start = workflow.index("  deploy-vps:")
    next_job = workflow.index("\n  resolve-pr-992-review-thread:", deploy_start)
    deploy = workflow[deploy_start:next_job]

    expected_gate = (
        "if: github.event_name == 'workflow_dispatch' && "
        "inputs.deploy_vps_via_public_ssh == true && "
        "github.ref == 'refs/heads/main'"
    )
    assert "name: Bootstrap MCP on VPS" in deploy
    assert expected_gate in deploy
    assert "github.event_name == 'push'" not in deploy
    assert "VPS_PASSWORD" in deploy
    assert "key:" not in deploy


def test_documented_password_paramiko_fallback_is_retired() -> None:
    knowledge = (ROOT.parents[1] / "AGENTS_KNOWLEDGE.md").read_text("utf-8")

    assert "#### VPS Connection Pattern (direct operator fallback via Paramiko)" not in knowledge
    assert "password=os.environ['VPS_PASSWORD']" not in knowledge
    assert "paramiko.AutoAddPolicy()" not in knowledge
    assert "password-based SSH examples and unknown-host acceptance;" in knowledge
    assert (
        "Contributor docs must not contain infrastructure addresses, credentials, "
        "OAuth application IDs or mutable production commands."
    ) in knowledge


def test_main_workflow_runs_real_memory_collection_post_install_canary() -> None:
    workflow = (
        ROOT.parents[1] / ".github" / "workflows" / "sovereign-chatgpt-mcp.yml"
    ).read_text("utf-8")

    assert "Verify Memory Gateway to Milvus collection canary" in workflow
    assert "memory_gateway_collection_canary" in workflow
    assert '"MEMORY_COLLECTION_CANARY_VERIFIED"' in workflow
    assert 'print(json.dumps(result, sort_keys=True, separators=(",", ":")))' in workflow
    assert 'result.get("collectionCreated") is True' in workflow
    assert 'result.get("recordInserted") is True' in workflow
    assert 'result.get("queryReadbackVerified") is True' in workflow
    assert 'result.get("vectorSearchVerified") is True' in workflow
    assert 'result.get("collectionDropped") is True' in workflow
    assert 'result.get("responseContentReturned") is False' in workflow
    assert 'result.get("secretValuesReturned") is False' in workflow
    assert 're.fullmatch(r"[0-9a-f]{64}", marker_sha256)' in workflow
    assert 'summary["evidenceSha256"] = hashlib.sha256(canonical).hexdigest()' in workflow


def test_main_workflow_runs_real_github_knowledge_post_install_canary_through_mcp() -> None:
    workflow = (
        ROOT.parents[1] / ".github" / "workflows" / "sovereign-chatgpt-mcp.yml"
    ).read_text("utf-8")
    dockerfile = (ROOT / "Dockerfile").read_text("utf-8")
    client = (ROOT / "github_knowledge_mcp_client.py").read_text("utf-8")

    assert "Verify GitHub Knowledge live canary" in workflow
    assert "Import public GitHub source and verify cleanup" in workflow
    assert "appleboy/ssh-action@0ff4204d59e8e51228ff73bce53f80d53301dee2" in workflow
    assert "capture_stdout: true" in workflow
    assert "steps.github-knowledge-canary.outputs.stdout" in workflow
    assert "Persist bounded GitHub Knowledge evidence" in workflow
    assert "Upload bounded GitHub Knowledge evidence" in workflow
    assert "github-knowledge-live-canary-${{ github.run_id }}" in workflow
    assert "sovereign.github-knowledge-live-canary-evidence.v1" in workflow
    assert "github_knowledge_canary.py" in workflow
    assert "github_knowledge_mcp_client.py" in workflow
    assert "github_knowledge_mcp_client.py" in dockerfile
    assert "EXPECTED_MCP_REVISION" in workflow
    assert "BACKEND_IMAGE_REFERENCE" in workflow
    assert "BACKEND_IMAGE_DIGEST" in workflow
    assert "BACKEND_REVISION" in workflow
    assert 'org.opencontainers.image.revision' in workflow
    assert "python /app/github_knowledge_mcp_client.py" in workflow
    assert "--timeout-seconds 600" in workflow
    assert 'TOOL_NAME = "github_knowledge_live_canary"' in client
    assert 'STATUS_TOOL_NAME = "mcp_host_command_status"' in client
    assert "streamable_http_client" in client
    assert "ClientSession" in client
    assert "await session.initialize()" in client
    assert "await session.call_tool(" in client
    assert '"GITHUB_KNOWLEDGE_LIVE_CANARY_VERIFIED"' in client
    assert '"cleanupZero"' in client
    assert '"secretValuesAbsent"' in client
    assert '"documentContentAbsent"' in client
    assert 'summary["evidenceSha256"] = hashlib.sha256(canonical).hexdigest()' in client


def test_main_workflow_runs_real_gotenberg_to_tika_post_install_canary() -> None:
    workflow = (
        ROOT.parents[1] / ".github" / "workflows" / "sovereign-chatgpt-mcp.yml"
    ).read_text("utf-8")
    workflow += "\n" + (
        ROOT / "deploy" / "install-and-verify-private-mcp-on-vps.sh"
    ).read_text("utf-8")

    assert "Verify Gotenberg to Tika live canary" in workflow
    assert "document_pipeline.py" in workflow
    assert "repository_skill_tools.py" in workflow
    assert "proven_learning_tools.py" in workflow
    assert "skill_supply_chain_tools.py" in workflow
    assert "openai_project_access_tools.py" in workflow
    assert "operational_governance_tools.py" in workflow
    assert "operational_assurance_tools.py" in workflow
    assert "skills/sovereign-operational-governance/SKILL.md" in workflow
    assert "/app/skills/sovereign-operational-governance/SKILL.md" in workflow
    assert "skills/sovereign-operational-assurance/SKILL.md" in workflow
    assert "/app/skills/sovereign-operational-assurance/SKILL.md" in workflow
    assert "runtime_capacity_snapshot" in workflow
    assert "document_pipeline_live_canary" in workflow
    assert "controller_run_external_event" in workflow
    assert 'server.broker.call(' in workflow
    assert '"DOCUMENT_PIPELINE_LIVE_CANARY_VERIFIED"' in workflow
    assert "33 * 1024 * 1024" in workflow
    assert 'result.get("sourcePersisted") is False' in workflow
    assert 'result.get("outputPersisted") is False' in workflow
    assert 'result.get("documentContentReturned") is False' in workflow
    assert 'result.get("secretValuesReturned") is False' in workflow
    assert 'summary["evidenceSha256"] = hashlib.sha256(canonical).hexdigest()' in workflow


def test_private_mcp_self_update_is_installed_and_bound_to_exact_revision() -> None:
    installer = (ROOT / "deploy" / "install-on-vps.sh").read_text("utf-8")
    updater = (ROOT / "deploy" / "self-update-chatgpt-mcp.sh").read_text("utf-8")
    service = (ROOT / "deploy" / "sovereign-chatgpt-mcp-self-update.service").read_text("utf-8")
    broker_copy_loop = installer.split("for file in broker.py", 1)[1].split("\ndone", 1)[0]

    assert "self_update.py" in broker_copy_loop
    assert 'install_managed_control_plane_file 0640 "$SOURCE_DIR/$file" "$BROKER_DIR/$file" "broker/$file"' in broker_copy_loop
    assert 'install -m 0750 "$SOURCE_DIR/deploy/self-update-chatgpt-mcp.sh"' in installer
    assert "SOVEREIGN_MCP_ENABLE_SELF_UPDATE" in installer
    assert 'git rev-parse origin/main' in updater
    assert '[[ "$ACTUAL_REVISION" == "$EXPECTED_REVISION" ]]' in updater
    assert 'git reset --hard "$EXPECTED_REVISION"' in updater
    assert 'SOVEREIGN_MCP_EXPECTED_REVISION="$EXPECTED_REVISION"' in updater
    assert 'SELF_UPDATE_TUNNEL_MODE="${SOVEREIGN_MCP_SELF_UPDATE_TUNNEL_MODE:-disabled}"' in updater
    assert 'SOVEREIGN_MCP_TUNNEL_MODE="$SELF_UPDATE_TUNNEL_MODE"' in updater
    assert 'SOVEREIGN_MCP_REQUIRE_TUNNEL=1' not in updater
    assert 'bash "$INSTALLER"' in updater
    assert 'recover_control_plane()' not in updater
    assert 'broker_rpc_ready()' in updater
    assert 'wait_for_broker_ready()' in updater
    assert '"action": "broker_health"' in updater
    assert 'write_status FAILED "${EXPECTED_REVISION:-}" "stage=${CURRENT_STAGE}; ${detail}; automatic rollback disabled"' in updater
    for stage in (
        "verify_end_to_end_worker_services",
        "verify_end_to_end_mcp_container",
        "verify_end_to_end_toolchain_services",
        "verify_end_to_end_toolchain_revision",
        "verify_end_to_end_toolchain_units",
        "verify_end_to_end_evidence_canary",
    ):
        assert f'CURRENT_STAGE="{stage}"' in updater
    assert 'docker exec sovereign-chatgpt-mcp test -S /run/sovereign-chatgpt-broker/operator.sock' in updater
    assert 'status=server.broker.status()' in updater
    assert 'mcp_protocol_health.py --url http://127.0.0.1:8090/mcp' in updater
    assert 'elif status == 502:' in updater
    assert '"error": "CI evidence acquisition failed"' in updater
    assert 'Aurion evidence lane returned an invalid boundary status' in updater
    assert 'body = error.read()' in updater
    assert 'parsed = json.loads(body.decode("utf-8")) if body else None' in updater
    assert updater.index('payload=sovereign') < updater.index('payload=aurion')
    assert 'if [[ "$SELF_UPDATE_TUNNEL_MODE" == "required" ]]; then' in updater
    assert 'systemctl is-active --quiet sovereign-openai-tunnel.service' in updater
    assert 'tunnel not required' in updater
    assert 'CURRENT_STAGE="completed"' in updater
    assert "StateDirectory=sovereign-chatgpt-self-update" in service
    assert "ConditionPathExists=/run/sovereign-chatgpt-broker/self-update.request.json" in service


def test_database_bootstrap_uses_real_binaries_and_authentication_canaries() -> None:
    script = (ROOT / "deploy" / "bootstrap-database.sh").read_text("utf-8")

    assert 'docker exec "$BACKEND_CONTAINER" "$PSQL_BIN" --version' in script
    assert 'docker exec "$BACKEND_CONTAINER" "$CREATEDB_BIN" --version' in script
    assert 'command -v psql' not in script
    assert 'production reader authentication canary failed' in script
    assert 'preview database authentication or DDL canary failed' in script
    assert 'reader_canary":true' in script
    assert 'preview_canary":true' in script


def test_tunnel_state_is_outside_root_only_install_directory() -> None:
    installer = (ROOT / "deploy" / "install-secure-tunnel.sh").read_text("utf-8")
    service = (ROOT / "deploy" / "sovereign-openai-tunnel.service").read_text("utf-8")

    assert 'TUNNEL_HOME="/var/lib/sovereign-tunnel"' in installer
    assert 'TUNNEL_SERVICE="/etc/systemd/system/sovereign-openai-tunnel.service"' in installer
    assert 'TUNNEL_PROFILE_SAMPLE="sample_mcp_remote_no_auth"' in installer
    assert 'TUNNEL_HEALTH_LISTEN_ADDR="${TUNNEL_HEALTH_LISTEN_ADDR:-127.0.0.1:9080}"' in installer
    assert 'TUNNEL_HEALTH_PORT <= 65535' in installer
    assert '--sample "$TUNNEL_PROFILE_SAMPLE"' in installer
    assert '--health-listen-addr "$TUNNEL_HEALTH_LISTEN_ADDR"' in installer
    assert 'systemctl stop sovereign-openai-tunnel.service' in installer
    assert '--health.listen-addr 127.0.0.1:0' in installer
    assert 'managed tunnel service did not stop before doctor' in installer
    assert 'for command in python3 runuser systemctl sha256sum; do' in installer
    assert 'for command in curl ' not in installer
    assert 'installed tunnel service still contains a curl-based MCP probe' in installer
    assert 'systemctl reset-failed sovereign-openai-tunnel.service' in installer
    assert 'TUNNEL_STATE="$(systemctl is-active sovereign-openai-tunnel.service' in installer
    assert 'WorkingDirectory=/var/lib/sovereign-tunnel' in service
    assert 'StateDirectory=sovereign-tunnel' in service
    assert 'ReadWritePaths=/var/lib/sovereign-tunnel' in service
    assert 'mcp_protocol_health.py --url http://127.0.0.1:8090/mcp' in service
    assert 'Restart=on-failure' in service
    assert 'StartLimitIntervalSec=60' in service
    assert 'StartLimitBurst=3' in service
    assert 'curl ' not in service
    full_installer = (ROOT / "deploy" / "install-on-vps.sh").read_text("utf-8")
    assert 'repeated malformed MCP requests detected after tunnel start' in full_installer
    assert 'SOVEREIGN_MCP_REQUIRE_TUNNEL' in full_installer
    assert 'TUNNEL_MODE="${SOVEREIGN_MCP_TUNNEL_MODE:-auto}"' in full_installer
    assert 'INSTALL_STAGE="verify_tunnel_configuration"' in full_installer
    assert 'Tunnel checks skipped for the tunnel-independent MCP profile.' in full_installer
    assert 'the selected MCP profile requires a valid tunnel.env' in full_installer
    assert 'tunnel installer returned without an active service' in full_installer
    assert 'SUCCESSFUL_MCP_REQUESTS' in full_installer
    assert 'MALFORMED_MCP_REQUESTS >= 2 && SUCCESSFUL_MCP_REQUESTS == 0' in full_installer
    assert '/opt/sovereign-chatgpt-tools/tunnel-home' not in installer
    assert '/opt/sovereign-chatgpt-tools/tunnel-home' not in service
