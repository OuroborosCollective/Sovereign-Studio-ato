from __future__ import annotations

import errno
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "deploy" / "install-on-vps.sh"
UPDATER = ROOT / "deploy" / "self-update-chatgpt-mcp.sh"


def test_installer_and_updater_have_valid_bash_syntax() -> None:
    completed = subprocess.run(
        ["bash", "-n", str(INSTALLER), str(UPDATER)],
        check=False,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0, completed.stderr


def test_broker_readiness_window_covers_observed_control_plane_restart_latency() -> None:
    installer = INSTALLER.read_text("utf-8")
    updater = UPDATER.read_text("utf-8")

    for script in (installer, updater):
        wait_block = script.split("wait_for_broker_ready() {", 1)[1].split("\n}", 1)[0]
        assert 'BROKER_READY_ATTEMPTS="${SOVEREIGN_MCP_BROKER_READY_ATTEMPTS:-90}"' in script
        assert 'for attempt in $(seq 1 "$BROKER_READY_ATTEMPTS")' in wait_block
        assert "BROKER_READY_ATTEMPTS >= 30" in script
        assert "BROKER_READY_ATTEMPTS <= 180" in script
        assert "seq 1 30" not in wait_block

    assert "did not become ready after ${BROKER_READY_ATTEMPTS}s" in installer


def test_private_mode_preflight_accepts_already_secure_protected_file_without_mutation() -> None:
    script = INSTALLER.read_text("utf-8")
    block = script.split("ensure_private_file_mode() {", 1)[1].split("\n}\n\nMANAGED_PRIVATE_FILE_ORIGINAL_ATTRS", 1)[0]

    assert 'INSTALL_STAGE="ensure_private_file_mode:${label}"' in block
    assert 'current_mode="$(stat -c \'%a\' -- "$file")"' in block
    assert 'if [[ "$current_mode" == "600" ]]; then\n    return 0\n  fi' in block
    assert 'private file mode read failed: label=$label file=$file' in block


def test_private_mode_preflight_repairs_only_bounded_protected_attributes() -> None:
    script = INSTALLER.read_text("utf-8")
    mode_block = script.split("ensure_private_file_mode() {", 1)[1].split("\n}\n\nMANAGED_PRIVATE_FILE_ORIGINAL_ATTRS", 1)[0]
    create_block = script.split("ensure_managed_env() {", 1)[1].split("\n}\n\nensure_private_file_mode()", 1)[0]

    assert 'chmod 0600 -- "$file"' in mode_block
    assert 'attrs="$(lsattr -d -- "$file"' in mode_block
    assert 'chattr -i -- "$file"' in mode_block
    assert 'chattr -a -- "$file"' in mode_block
    assert 'chattr +a -- "$file"' in mode_block
    assert 'chattr +i -- "$file"' in mode_block
    assert "private file mode repair failed without protected attributes" in mode_block
    assert "private file mode remains unsafe after repair" in mode_block
    assert 'INSTALL_STAGE="ensure_managed_environment:${label}"' in create_block
    assert 'attrs="$(lsattr -d -- "$parent"' in create_block
    assert 'managed environment creation failed without protected parent attributes' in create_block
    assert 'managed environment parent immutable-bit restore failed' in create_block
    assert 'managed environment parent append-only-bit restore failed' in create_block


def test_env_update_falls_back_when_replace_and_chmod_are_not_permitted(tmp_path, monkeypatch) -> None:
    script = INSTALLER.read_text("utf-8")
    marker = 'python3 - "$file" "$key" "$value" <<\'PY\'\n'
    embedded = script.split(marker, 1)[1].split("\nPY\n  then", 1)[0]
    target = tmp_path / ".env"
    target.write_text("ALPHA=old\nOTHER=kept\n", "utf-8")
    target.chmod(0o600)
    original_replace = Path.replace
    original_chmod = os.chmod

    def deny_atomic_replace(self: Path, destination: Path) -> Path:
        if self.name == ".env.tmp":
            raise OSError(errno.EPERM, "operation not permitted")
        return original_replace(self, destination)

    def deny_target_chmod(path: str | bytes | os.PathLike[str] | os.PathLike[bytes], mode: int) -> None:
        if Path(path) == target:
            raise OSError(errno.EPERM, "operation not permitted")
        original_chmod(path, mode)

    monkeypatch.setattr(Path, "replace", deny_atomic_replace)
    monkeypatch.setattr(os, "chmod", deny_target_chmod)
    monkeypatch.setattr(sys, "argv", ["set-value", str(target), "ALPHA", "new"])
    exec(compile(embedded, "embedded-set-value", "exec"), {})

    assert target.read_text("utf-8") == "ALPHA=new\nOTHER=kept\n"
    assert os.stat(target).st_mode & 0o777 == 0o600
    assert not target.with_suffix(".env.tmp").exists()


def test_env_update_rejects_unfixable_public_mode(tmp_path, monkeypatch) -> None:
    script = INSTALLER.read_text("utf-8")
    marker = 'python3 - "$file" "$key" "$value" <<\'PY\'\n'
    embedded = script.split(marker, 1)[1].split("\nPY\n  then", 1)[0]
    target = tmp_path / ".env"
    target.write_text("ALPHA=old\n", "utf-8")
    target.chmod(0o644)
    original_replace = Path.replace
    original_chmod = os.chmod

    def deny_atomic_replace(self: Path, destination: Path) -> Path:
        if self.name == ".env.tmp":
            raise OSError(errno.EPERM, "operation not permitted")
        return original_replace(self, destination)

    def deny_target_chmod(path: str | bytes | os.PathLike[str] | os.PathLike[bytes], mode: int) -> None:
        if Path(path) == target:
            raise OSError(errno.EPERM, "operation not permitted")
        original_chmod(path, mode)

    monkeypatch.setattr(Path, "replace", deny_atomic_replace)
    monkeypatch.setattr(os, "chmod", deny_target_chmod)
    monkeypatch.setattr(sys, "argv", ["set-value", str(target), "ALPHA", "new"])

    try:
        exec(compile(embedded, "embedded-set-value", "exec"), {})
    except PermissionError as exc:
        assert "unsafe mode" in str(exc)
    else:
        raise AssertionError("unfixable public mode must be rejected")

    assert not target.with_suffix(".env.tmp").exists()


def test_compose_preflight_runs_before_host_control_plane_restart() -> None:
    script = INSTALLER.read_text("utf-8")

    compose_index = script.index('INSTALL_STAGE="compose_preflight"')
    start_index = script.index('INSTALL_STAGE="start_host_control_plane"')
    worker_restart_index = script.index("systemctl restart sovereign-chatgpt-command-worker.service", start_index)
    broker_restart_index = script.index("systemctl restart sovereign-chatgpt-broker.service", start_index)
    container_replace_index = script.index('INSTALL_STAGE="replace_mcp_container"')

    assert compose_index < start_index < worker_restart_index < container_replace_index
    assert compose_index < start_index < broker_restart_index < container_replace_index


def test_proxy_preflight_precedes_control_plane_mutations() -> None:
    script = INSTALLER.read_text("utf-8")
    preflight = script.index('INSTALL_STAGE="auth_proxy_public_routing_preflight"')
    backup = script.index('INSTALL_STAGE="backup_existing_control_plane"')
    replace = script.index('INSTALL_STAGE="replace_mcp_container"')
    final_check = script.index('INSTALL_STAGE="verify_auth_proxy_public_routing"')
    assert preflight < backup < replace < final_check
    assert '"$SOURCE_DIR/deploy/repair-auth-proxy-routing.py" --preflight' in script[preflight:backup]
    assert '|| fail "public auth proxy prerequisite check failed before MCP installation"' in script[preflight:backup]
    assert '"$SOURCE_DIR/deploy/repair-auth-proxy-routing.py"' in script[final_check:]
    assert '|| fail "public auth proxy verification failed after MCP installation"' in script[final_check:]


def test_failed_mcp_release_keeps_target_revision_and_manual_recovery_evidence(tmp_path) -> None:
    installer = INSTALLER.read_text("utf-8")
    handler = installer.split("on_installer_exit() {", 1)[1].split("\ntrap on_installer_exit EXIT", 1)[0]
    backup = tmp_path / "manual-recovery"
    backup.mkdir()
    manifest = backup / "manifest.tsv"
    manifest.write_text("fixture backup\n", "utf-8")
    marker = tmp_path / "runtime-image"
    marker.write_text("candidate\n", "utf-8")
    harness = r'''
set -Eeuo pipefail
INSTALL_STAGE=verify_auth_proxy_public_routing
INSTALL_FAILURE_REASON="public routing check failed"
INSTALL_COMPLETED=0
ROLLBACK_ARMED=1
TOOLCHAIN_ROLLBACK_ARMED=1
ROLLBACK_DIR="$1"
RUNTIME_MARKER="$2"
recover_previous_control_plane() { printf 'predecessor\n' > "$RUNTIME_MARKER"; }
rollback_revision_bound_toolchain() { return 0; }
'''
    completed = subprocess.run(
        ["bash", "-c", harness + "on_installer_exit() {" + handler + "\ntrap on_installer_exit EXIT\nexit 9",
         "installer-failure", str(backup), str(marker)],
        capture_output=True, text=True, check=False,
    )
    assert completed.returncode == 9
    assert marker.read_text("utf-8") == "candidate\n"
    assert manifest.read_text("utf-8") == "fixture backup\n"
    assert "rollback_attempted=0" in completed.stderr
    assert "toolchain_rollback=disabled" in completed.stderr
    assert "verify_auth_proxy_public_routing" in completed.stderr


def test_failed_self_update_records_failure_without_recreating_the_service(tmp_path) -> None:
    updater = UPDATER.read_text("utf-8")
    handler = updater.split("handle_failure() {", 1)[1].split("\non_error() {", 1)[0]
    trace = tmp_path / "events"
    harness = r'''
set -Eeuo pipefail
TRACE="$1"
CURRENT_STAGE=verify_end_to_end_mcp_container
EXPECTED_REVISION=fixture
TOOLCHAIN_ROLLBACK_VERIFIED=0
rollback_toolchain_if_changed() { printf 'restore toolchain\n' >> "$TRACE"; }
recover_control_plane() { printf 'restore control plane\n' >> "$TRACE"; }
write_status() { printf '%s\n' "$@" >> "$TRACE"; }
'''
    completed = subprocess.run(
        ["bash", "-c", harness + "handle_failure() {" + handler + "\nhandle_failure 8 'failed checks'",
         "self-update-failure", str(trace)],
        capture_output=True, text=True, check=False,
    )
    assert completed.returncode == 8
    assert trace.read_text().splitlines() == [
        "FAILED",
        "fixture",
        "stage=verify_end_to_end_mcp_container; failed checks; automatic rollback disabled",
    ]


def test_only_managed_environment_overlays_are_backed_up_and_mutated() -> None:
    script = INSTALLER.read_text("utf-8")

    assert 'backup_control_plane_file "$MANAGED_ENV"' in script
    assert 'backup_control_plane_file "$BACKEND_MANAGED_ENV"' in script
    assert 'backup_control_plane_file "$BROKER_ENV"' in script
    assert 'backup_control_plane_file "$ENV_FILE"' not in script
    assert 'backup_control_plane_file "$BACKEND_ENV_PATH"' not in script
    assert 'set_value "$ENV_FILE"' not in script
    assert 'set_value "$BACKEND_ENV_PATH"' not in script
    assert 'sed -i' not in script or '"$ENV_FILE"' not in script.split('sed -i', 1)[1]
    assert '>> "$ENV_FILE"' not in script
    assert 'set_value "$MANAGED_ENV" SOVEREIGN_OWNER_REQUEST_KEY' in script
    assert 'set_value "$BACKEND_MANAGED_ENV" SOVEREIGN_OWNER_REQUEST_KEY' in script


def test_self_update_persists_only_bounded_installer_stage_evidence() -> None:
    updater = UPDATER.read_text("utf-8")

    assert 'INSTALL_LOG="$(mktemp)"' in updater
    assert "grep -E '^install blocked: stage='" in updater
    assert "cut -c1-1200" in updater
    assert "installer failed without bounded stage evidence" in updater
    assert 'write_status FAILED "$EXPECTED_REVISION"' in updater
    assert "cat \"$INSTALL_LOG\"" not in updater
    assert "tail -n 200 \"$INSTALL_LOG\"" not in updater


def test_immutable_image_pull_wait_is_bounded_and_failure_classified() -> None:
    installer = INSTALLER.read_text("utf-8")

    assert 'MCP_IMAGE_PULL_ATTEMPTS="${SOVEREIGN_MCP_IMAGE_PULL_ATTEMPTS:-36}"' in installer
    assert 'MCP_IMAGE_PULL_DELAY_SECONDS="${SOVEREIGN_MCP_IMAGE_PULL_DELAY_SECONDS:-10}"' in installer
    assert 'classify_mcp_image_pull_failure()' in installer
    assert "printf 'image_not_published\\n'" in installer
    assert "printf 'registry_auth_denied\\n'" in installer
    assert "printf 'registry_transport\\n'" in installer
    assert "printf 'unexpected_pull_failure\\n'" in installer
    assert installer.index("printf 'registry_auth_denied\\n'") < installer.index("printf 'image_not_published\\n'")
    assert 'no basic auth credentials' in installer
    assert 'failed to resolve reference' in installer
    assert 'wait_for_exact_mcp_image' in installer
    assert 'docker pull "$MCP_TAGGED_IMAGE"' in installer
    assert 'attempt=$attempt/$MCP_IMAGE_PULL_ATTEMPTS' in installer
    assert 'attempts=$MCP_IMAGE_PULL_ATTEMPTS' in installer
    assert 'sleep "$MCP_IMAGE_PULL_DELAY_SECONDS"' in installer
    assert 'cat "$pull_log"' not in installer
    assert 'tail -n 200 "$pull_log"' not in installer


def test_self_update_uses_ephemeral_secret_safe_registry_auth() -> None:
    updater = UPDATER.read_text("utf-8")

    assert 'CURRENT_STAGE="prepare_registry_auth"' in updater
    assert 'REGISTRY_AUTH_DIR="$(mktemp -d)"' in updater
    assert 'cleanup_sensitive_runtime()' in updater
    assert 'rm -rf "$ASKPASS_DIR" "$REGISTRY_AUTH_DIR"' in updater
    assert 'protected GHCR metadata file has unsafe permissions' in updater
    assert 'https://api.github.com/user' in updater
    assert 'SOVEREIGN_GHCR_USERNAME' in updater
    assert 'SOVEREIGN_GHCR_TOKEN' in updater
    assert 'Path(sys.argv[1]).write_text' in updater
    assert 'chmod 0600 "$REGISTRY_AUTH_DIR/config.json"' in updater
    assert 'export DOCKER_CONFIG="$REGISTRY_AUTH_DIR"' in updater
    assert 'unset SOVEREIGN_GHCR_USERNAME SOVEREIGN_GHCR_TOKEN REGISTRY_TOKEN' in updater
    assert 'docker login' not in updater
    assert 'echo "$REGISTRY_TOKEN"' not in updater
    assert 'printf \'%s\' "$REGISTRY_TOKEN"' not in updater


def test_validated_self_update_wrapper_survives_wider_installer_rollback() -> None:
    installer = INSTALLER.read_text("utf-8")

    assert 'SELF_UPDATE_BIN="$BIN_DIR/self-update-chatgpt-mcp"' in installer
    assert 'bash -n "$SOURCE_DIR/deploy/self-update-chatgpt-mcp.sh"' in installer
    assert 'SELF_UPDATE_NEXT="$(mktemp "$BIN_DIR/.self-update-chatgpt-mcp.XXXXXX")"' in installer
    assert 'mv -f "$SELF_UPDATE_NEXT" "$SELF_UPDATE_BIN"' in installer
    assert 'backup_control_plane_file "$BIN_DIR/self-update-chatgpt-mcp"' not in installer
    assert 'install -m 0750 "$SOURCE_DIR/deploy/self-update-chatgpt-mcp.sh" "$BIN_DIR/self-update-chatgpt-mcp"' not in installer
