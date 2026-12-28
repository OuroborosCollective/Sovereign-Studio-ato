"""Read-only, SHA-pinned Ashen advisor bridge for the existing Sovereign broker.

The existing Ashen director_bridge.py owns all Unity/Git/Image/MCP readbacks.
This module only validates authorized input and invokes that single owner.
No new network listeners, mutation tools, Unity state, or persistent issue files.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import selectors
import signal
import subprocess
import sys
import tempfile
import time
from typing import Any

SHA = re.compile(r"^[0-9a-f]{40}$")
IMAGE = re.compile(r"^sha256:[0-9a-f]{64}$")
DEPT = re.compile(r"^[a-z][a-z0-9_]{2,48}$")
REPO = "https://github.com/OuroborosCollective/ARPG-ARE-D4SC-LOGIC"
ROOT = Path("/var/lib/unityarpg/.local/share/are-arpg")
MAX_ISSUE_BYTES = 32768
MAX_BRIDGE_OUTPUT_BYTES = 262144
# Owner-approved exact pre-upgrade and LTS migration pins.
SUPPORTED_EDITOR_PINS = frozenset({"6000.6.8f1", "6000.7.1f1"})
BRIDGE_TIMEOUT_SECONDS = 100
BRIDGE_CLEANUP_GRACE_SECONDS = 35
ADVICE_TIMEOUT_SECONDS = 140
CONSULT_TIMEOUT_SECONDS = 170


def remaining_seconds(deadline: float, limit: float, *, reserve: float = 0) -> float:
    """Operational subprocess budget only; never simulation or game time."""
    remaining = min(limit, deadline - time.monotonic() - reserve)
    if remaining <= 0:
        raise RuntimeError("ASHEN_OPERATION_TIMEOUT")
    return remaining


def run_bridge(argv: list[str], *, timeout: float,
               cleanup_grace: float = BRIDGE_CLEANUP_GRACE_SECONDS) -> subprocess.CompletedProcess:
    """Bound bridge output and allow its canonical SIGTERM cleanup before reaping.

    The bridge owns its Docker containers and child process groups. A forced
    kill cannot prove that cleanup happened and must be reported as unverified.
    """
    if timeout <= 0 or cleanup_grace <= 0:
        raise ValueError("ASHEN_INVALID_PROCESS_LIMITS")
    deadline = time.monotonic() + timeout
    with subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          start_new_session=True) as process:
        with selectors.DefaultSelector() as selector:
            buffers = {}
            for stream in (process.stdout, process.stderr):
                os.set_blocking(stream.fileno(), False)
                buffers[stream] = bytearray()
                selector.register(stream, selectors.EVENT_READ)

            def drain(wait: float, *, retain: bool) -> None:
                for key, _ in selector.select(max(0, min(wait, 0.1))):
                    stream = key.fileobj
                    try:
                        chunk = os.read(stream.fileno(), 8192)
                    except BlockingIOError:
                        continue
                    if not chunk:
                        selector.unregister(stream)
                        stream.close()
                    elif retain:
                        if len(buffers[stream]) + len(chunk) > MAX_BRIDGE_OUTPUT_BYTES:
                            raise RuntimeError("ASHEN_BRIDGE_OUTPUT_LIMIT")
                        buffers[stream].extend(chunk)

            try:
                while selector.get_map() or process.poll() is None:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise RuntimeError("ASHEN_BRIDGE_TIMEOUT")
                    drain(remaining, retain=True)
                return subprocess.CompletedProcess(
                    argv, process.returncode, bytes(buffers[process.stdout]),
                    bytes(buffers[process.stderr]))
            except BaseException:
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                cleanup_deadline = time.monotonic() + cleanup_grace
                while selector.get_map() or process.poll() is None:
                    remaining = cleanup_deadline - time.monotonic()
                    if remaining <= 0:
                        break
                    # Discard after failure; cleanup may log, but cannot grow memory.
                    drain(remaining, retain=False)
                if selector.get_map() or process.poll() is None:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.wait(timeout=3)
                    raise RuntimeError("ASHEN_BRIDGE_CLEANUP_UNVERIFIED") from None
                raise

def editor_pin_from_bytes(raw: bytes) -> str:
    """Resolve one exact supported editor version from a revision-bound Unity project file."""
    if not isinstance(raw, bytes) or len(raw) > 4096:
        raise ValueError("ASHEN_UNITY_PIN_MISMATCH")
    try:
        lines = raw.decode("utf-8", "strict").splitlines()
    except UnicodeError as exc:
        raise ValueError("ASHEN_UNITY_PIN_MISMATCH") from exc
    pins = [line.partition(":")[2].strip() for line in lines
            if line.startswith("m_EditorVersion:")]
    if len(pins) != 1 or pins[0] not in SUPPORTED_EDITOR_PINS:
        raise ValueError("ASHEN_UNITY_PIN_MISMATCH")
    return pins[0]


def source_editor_pin(worktree: Path, source_sha: str, deadline: float) -> str:
    """The caller must first verify owner, origin, exact source revision and clean inputs."""
    if not SHA.fullmatch(source_sha):
        raise ValueError("ASHEN_REVISION_MISMATCH")
    proc = subprocess.run(["git", "-C", str(worktree), "show",
                           f"{source_sha}:ProjectSettings/ProjectVersion.txt"],
                          capture_output=True, check=False,
                          timeout=remaining_seconds(deadline, 12))
    if proc.returncode:
        raise ValueError("ASHEN_UNITY_PIN_MISMATCH")
    return editor_pin_from_bytes(proc.stdout)


def validate_owner(owner_mode: bool) -> bool:
    if owner_mode is not True:
        raise ValueError("ASHEN_OWNER_REQUIRED")
    return True

def select_departments(values: Any, allowed: set[str],
                       *, full_council: bool = False) -> tuple[str, ...]:
    """Require explicit full-council intent; normal consultations use <=3 specialists."""
    if type(full_council) is not bool or not isinstance(allowed, set) or not isinstance(values, list):
        raise ValueError("ASHEN_INVALID_COUNCIL")
    bound = 28 if full_council else 3
    if not 1 <= len(values) <= bound:
        raise ValueError("ASHEN_COUNCIL_LIMIT")
    seen: set[str] = set()
    for name in values:
        if not isinstance(name, str) or not DEPT.fullmatch(name) or name not in allowed:
            raise ValueError("ASHEN_UNKNOWN_DEPARTMENT")
        if name in seen:
            raise ValueError("ASHEN_DUPLICATE_DEPARTMENT")
        seen.add(name)
    return tuple(values)

def validate_advice(values: Any, source_sha: str, unity_sha: str,
                    *, departments: set[str] | None = None) -> tuple[dict[str, Any], bytes]:
    if not isinstance(values, dict) or set(values) != {
            "department", "expected_source_sha", "expected_unity_sha", "issues"}:
        raise ValueError("ASHEN_INVALID_TOOL_ARGUMENTS")
    for key, pin in (("expected_source_sha", source_sha), ("expected_unity_sha", unity_sha)):
        if not isinstance(pin, str) or not SHA.fullmatch(pin) or values[key] != pin:
            raise ValueError("ASHEN_REVISION_MISMATCH")
    department = values["department"]
    if not isinstance(department, str) or not DEPT.fullmatch(department):
        raise ValueError("ASHEN_INVALID_DEPARTMENT")
    if departments is not None and department not in departments:
        raise ValueError("ASHEN_UNKNOWN_DEPARTMENT")
    issues = values["issues"]
    if not isinstance(issues, list) or not 1 <= len(issues) <= 64:
        raise ValueError("ASHEN_ISSUE_LIST_INVALID")
    seen = set()
    for item in issues:
        if not isinstance(item, dict) or set(item) != {"number", "state", "title", "url"}:
            raise ValueError("ASHEN_ISSUE_SCHEMA")
        n = item["number"]
        if type(n) is not int or n < 1 or n > 10000000 or n in seen:
            raise ValueError("ASHEN_ISSUE_ID")
        seen.add(n)
        if item["state"] not in ("open", "closed"):
            raise ValueError("ASHEN_ISSUE_STATE")
        title = item["title"]
        if not isinstance(title, str) or not 1 <= len(title) <= 300:
            raise ValueError("ASHEN_ISSUE_TITLE")
        if item["url"] != REPO + "/issues/" + str(n):
            raise ValueError("ASHEN_ISSUE_REPOSITORY")
    raw = json.dumps({"issues": issues}, ensure_ascii=True, sort_keys=True,
                     separators=(",", ":")).encode("utf-8")
    if len(raw) > MAX_ISSUE_BYTES:
        raise ValueError("ASHEN_ISSUE_BYTE_LIMIT")
    return {"department": department,
            "sourceVerification": "CALLER_SUPPLIED_UNVERIFIED"}, raw

class AshenBrokerAdapter:
    def __init__(self, private_owner_mode: bool):
        self.owner = private_owner_mode

    def _config(self, source: str, unity: str, *, deadline: float | None = None):
        validate_owner(self.owner)
        if deadline is None:
            deadline = time.monotonic() + 40
        root_text = os.environ.get("SOVEREIGN_MCP_ASHEN_SOURCE_ROOT", "")
        source_pin = os.environ.get("SOVEREIGN_MCP_ASHEN_SOURCE_SHA", "")
        unity_pin = os.environ.get("SOVEREIGN_MCP_ASHEN_UNITY_SHA", "")
        image_id = os.environ.get("SOVEREIGN_MCP_ASHEN_IMAGE_ID", "")
        if not root_text or not SHA.fullmatch(source_pin) or not SHA.fullmatch(unity_pin) or not IMAGE.fullmatch(image_id):
            raise ValueError("ASHEN_RUNTIME_NOT_CONFIGURED")
        if source != source_pin or unity != unity_pin:
            raise ValueError("ASHEN_REVISION_MISMATCH")
        worktree = Path(root_text).resolve(strict=True)
        if worktree == ROOT or not worktree.is_relative_to(ROOT):
            raise ValueError("ASHEN_UNTRUSTED_SOURCE_PATH")
        # Verify the executable's checkout before reading its catalog or starting
        # Python. A bridge cannot independently attest its own unverified source.
        source_head = subprocess.run(["git", "-C", str(worktree), "rev-parse", "HEAD"],
                                     capture_output=True, check=False,
                                     timeout=remaining_seconds(deadline, 12))
        source_status = subprocess.run(["git", "-C", str(worktree), "status", "--porcelain"],
                                       capture_output=True, check=False,
                                       timeout=remaining_seconds(deadline, 12))
        source_remote = subprocess.run(["git", "-C", str(worktree), "remote", "get-url", "origin"],
                                       capture_output=True, check=False,
                                       timeout=remaining_seconds(deadline, 12))
        if (source_head.returncode or source_status.returncode or source_remote.returncode
                or source_head.stdout.decode().strip() != source_pin
                or source_status.stdout
                or source_remote.stdout.decode().strip().rstrip("/").removesuffix(".git").lower() != REPO.lower()):
            raise ValueError("ASHEN_SOURCE_READBACK_MISMATCH")
        return worktree, source_pin, unity_pin, image_id

    def advice(self, values: dict[str, Any], *, deadline: float | None = None) -> dict[str, Any]:
        if not isinstance(values, dict):
            raise ValueError("ASHEN_INVALID_TOOL_ARGUMENTS")
        if deadline is None:
            deadline = time.monotonic() + ADVICE_TIMEOUT_SECONDS
        worktree, source_sha, unity_sha, image_id = self._config(
            values.get("expected_source_sha"), values.get("expected_unity_sha"), deadline=deadline)
        catalog_path = worktree / "Tools/Director/neural_catalog.json"
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        editor_pin = source_editor_pin(worktree, source_sha, deadline)
        if catalog.get("unity") != editor_pin:
            raise ValueError("ASHEN_UNITY_PIN_MISMATCH")
        departments = {x["id"] for x in catalog["departments"]}
        meta, raw = validate_advice(values, source_sha, unity_sha, departments=departments)
        # Reserve the complete canonical cleanup phase inside the caller budget.
        bridge_timeout = remaining_seconds(deadline, BRIDGE_TIMEOUT_SECONDS,
                                           reserve=BRIDGE_CLEANUP_GRACE_SECONDS)
        with tempfile.TemporaryDirectory(prefix="ashen-issue-", dir=str(ROOT)) as tmp:
            p = Path(tmp) / "issues.json"
            p.write_bytes(raw)
            p.chmod(0o644)
            argv = [sys.executable,
                    str(worktree / "Tools/Director/neural_hub/director_bridge.py"),
                    "--source", str(worktree), "--source-sha", source_sha,
                    "--unity-sha", unity_sha, "--issues-file", str(p),
                    "--image-id", image_id, "--department", meta["department"]]
            proc = run_bridge(argv, timeout=bridge_timeout,
                              cleanup_grace=BRIDGE_CLEANUP_GRACE_SECONDS)
        if proc.returncode != 0 or len(proc.stdout) > 262144 or len(proc.stderr) > 262144:
            raise RuntimeError("ASHEN_VERIFIED_BRIDGE_FAILED")
        data = json.loads(proc.stdout.decode("utf-8", "strict"))
        if (data.get("status") != "ADVISORY_ONLY" or data.get("execution") != "NONE"
                or data.get("sourceRevisionClaim") != source_sha
                or data.get("unityWorktreeShaVerified") != unity_sha
                or data.get("department") != meta["department"]
                or data.get("runtimeVerified") is not False
                or data.get("unityRuntimeVerified") is not False
                or data.get("issueDigest") != hashlib.sha256(raw).hexdigest()):
            raise ValueError("ASHEN_UNTRUSTED_PROBE_OUTPUT")
        return {"ok": True, "status": "ADVISORY_ONLY",
                "unityEditorVersion": editor_pin,
                "inputSource": meta["sourceVerification"], "result": data}

    def status(self, values: dict[str, Any], *, deadline: float | None = None) -> dict[str, Any]:
        if not isinstance(values, dict) or set(values) != {"expected_source_sha", "expected_unity_sha"}:
            raise ValueError("ASHEN_INVALID_TOOL_ARGUMENTS")
        if deadline is None:
            deadline = time.monotonic() + 40
        worktree, source_sha, unity_sha, _ = self._config(values["expected_source_sha"],
                                                values["expected_unity_sha"], deadline=deadline)
        editor_pin = source_editor_pin(worktree, source_sha, deadline)
        config = "/var/lib/unityarpg/.local/share/unity-game-director/project.json"
        director = "/var/lib/unityarpg/.local/share/unity-game-director/scripts/director.py"
        proc = subprocess.run(["runuser", "-u", "unityarpg", "--", sys.executable,
                               director, "--config", config, "project_status"],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              check=False, timeout=remaining_seconds(deadline, 35))
        if proc.returncode or len(proc.stdout) > 262144:
            raise RuntimeError("ASHEN_DIRECTOR_STATUS_FAILED")
        data = json.loads(proc.stdout.decode("utf-8", "strict"))
        details = data.get("data") if isinstance(data, dict) else None
        if (data.get("ok") is not True or data.get("action") != "project_status"
                or not isinstance(details, dict)
                or details.get("source_commit_sha") != unity_sha
                or details.get("unity_version") != editor_pin):
            raise ValueError("ASHEN_UNITY_REVISION_MISMATCH")
        project_root = Path(str(details.get("project_root", ""))).resolve(strict=True)
        if (not project_root.is_relative_to(Path("/var/lib/unityarpg/workspaces"))
                or details.get("tracked_changes") != []
                or details.get("untracked_game_inputs") != []):
            raise ValueError("ASHEN_UNITY_INPUTS_UNVERIFIED")
        def git_as_owner(*args):
            proc = subprocess.run(["runuser", "-u", "unityarpg", "--", "git",
                                   "-C", str(project_root), *args],
                                  capture_output=True, check=False,
                                  timeout=remaining_seconds(deadline, 15))
            if proc.returncode or len(proc.stdout) > 262144:
                raise ValueError("ASHEN_GIT_READBACK_FAILED")
            return proc.stdout
        head = git_as_owner("rev-parse", "HEAD").decode().strip()
        remote = git_as_owner("remote", "get-url", "origin").decode().strip()
        if (head != unity_sha or
                remote.rstrip("/").removesuffix(".git").lower() != REPO.lower()):
            raise ValueError("ASHEN_UNITY_GIT_ORIGIN_OR_SHA_MISMATCH")
        if editor_pin_from_bytes(git_as_owner("show", f"{unity_sha}:ProjectSettings/ProjectVersion.txt")) != editor_pin:
            raise ValueError("ASHEN_UNITY_PIN_MISMATCH")
        porcelain = git_as_owner("status", "--porcelain=v1", "--untracked-files=all")
        if b"ProjectSettings/ProjectVersion.txt" in porcelain:
            raise ValueError("ASHEN_UNITY_PIN_MISMATCH")
        return {"ok": True, "status": "DIRECTOR_READ_ONLY", "sourceRevision": source_sha,
                "unityEditorVersion": editor_pin,
                "unityWorktreeSha": unity_sha, "processUser": "unityarpg",
                "worktreeDirty": bool(porcelain), "gitStatusEntries": len(porcelain.splitlines()),
                "gitStatusSha256": hashlib.sha256(porcelain).hexdigest(),
                "runtimeVerified": False, "execution": "NONE"}

    def sources(self, values: dict[str, Any]) -> dict[str, Any]:
        """Inspect pinned, checked-in external source metadata only."""
        if not isinstance(values, dict) or set(values) != {"expected_source_sha", "expected_unity_sha"}:
            raise ValueError("ASHEN_INVALID_TOOL_ARGUMENTS")
        deadline = time.monotonic() + 55
        status = self.status(values, deadline=deadline)
        root, source_sha, _, _ = self._config(values["expected_source_sha"], values["expected_unity_sha"],
                                            deadline=deadline)
        catalog_bytes = (root / "Tools/Director/neural_hub/upstream_sources.json").read_bytes()
        catalog = json.loads(catalog_bytes.decode("utf-8", "strict"))
        entries = catalog.get("sources")
        if not isinstance(entries, list) or not 0 < len(entries) <= 64:
            raise ValueError("ASHEN_SOURCES_CATALOG_INVALID")
        safe = []
        for entry in entries:
            if not isinstance(entry, dict):
                raise ValueError("ASHEN_SOURCE_INVALID")
            if not isinstance(entry.get("id"), str) or not isinstance(entry.get("repository"), str):
                raise ValueError("ASHEN_SOURCE_INVALID")
            safe.append({
                "id": entry["id"], "repository": entry["repository"],
                "sourceSha": entry.get("sourceSha"),
                "license": entry.get("license"),
                "installedVerified": bool(entry.get("installedVerified") is True),
                "unityBuildVerified": bool(entry.get("unityBuildVerified") is True),
            })
        return {
            "ok": True, "status": "SOURCES_READ_ONLY", "sourceRevision": source_sha,
            "catalogSha256": hashlib.sha256(catalog_bytes).hexdigest(),
            "sourceRevisionVerified": True, "sourceCount": len(safe), "sources": safe,
            "unityWorktreeDirty": status["worktreeDirty"],
            "execution": "NONE", "runtimeVerified": False,
        }

    def consult(self, values: dict[str, Any]) -> dict[str, Any]:
        """Consult only explicitly named departments, never auto-broadcast."""
        if not isinstance(values, dict) or set(values) != {
            "expected_source_sha", "expected_unity_sha", "departments",
            "issues", "full_council"
        }:
            raise ValueError("ASHEN_INVALID_TOOL_ARGUMENTS")
        deadline = time.monotonic() + CONSULT_TIMEOUT_SECONDS
        root, source_sha, _, _ = self._config(values["expected_source_sha"], values["expected_unity_sha"],
                                    deadline=deadline)
        catalog = json.loads((root / "Tools/Director/neural_catalog.json").read_text(encoding="utf-8"))
        editor_pin = source_editor_pin(root, source_sha, deadline)
        if catalog.get("unity") != editor_pin:
            raise ValueError("ASHEN_UNITY_PIN_MISMATCH")
        allowed = {item["id"] for item in catalog["departments"]}
        departments = select_departments(values["departments"], allowed,
                                         full_council=values["full_council"])
        before = self.status({
            "expected_source_sha": values["expected_source_sha"],
            "expected_unity_sha": values["expected_unity_sha"],
        }, deadline=deadline)
        advisors = []
        snapshot_id = None
        digest = None
        for department in departments:
            remaining_seconds(deadline, CONSULT_TIMEOUT_SECONDS)
            result = self.advice({
                "expected_source_sha": values["expected_source_sha"],
                "expected_unity_sha": values["expected_unity_sha"],
                "department": department, "issues": values["issues"],
            }, deadline=deadline)
            r = result["result"]
            if snapshot_id is not None and r["snapshotId"] != snapshot_id:
                raise ValueError("ASHEN_COUNCIL_SNAPSHOT_DRIFT")
            if digest is not None and r["issueDigest"] != digest:
                raise ValueError("ASHEN_COUNCIL_ISSUE_DRIFT")
            snapshot_id, digest = r["snapshotId"], r["issueDigest"]
            advisors.append({
                "department": department, "status": r["advisorStatus"],
                "proposal": r.get("proposal"), "snapshotId": snapshot_id,
            })
        after = self.status({
            "expected_source_sha": values["expected_source_sha"],
            "expected_unity_sha": values["expected_unity_sha"],
        }, deadline=deadline)
        if before != after:
            raise ValueError("ASHEN_COUNCIL_GIT_STATUS_DRIFT")
        return {
            "ok": True, "status": "ADVISORY_ONLY", "execution": "NONE",
            "count": len(advisors), "advisors": advisors,
            "snapshotId": snapshot_id, "issueDigest": digest,
            "inputSource": "CALLER_SUPPLIED_UNVERIFIED",
            "unityWorktreeDirty": after["worktreeDirty"],
            "runtimeVerified": False,
        }
