from __future__ import annotations

import asyncio
import os
from pathlib import Path
import sys
import types

import pytest

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

import owner_input_runtime as runtime
from agent_runtime import cognitive_swarm_agents as swarm_runtime


def test_allowlisted_target_is_derived_from_configured_root(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_INPUT_ROOT", str(tmp_path))

    targets = runtime._target_map()

    assert {
        "openrouter_api_key",
        "revolver_provider_key",
        "notion_integration_token",
        "n8n_sovereign_api_key",
        "n8n_aurion_api_key",
        "hf_publication_rights",
        "hf_cag_staging_publish_request",
        "proven_learning_confirmation",
    }.issubset(set(targets))
    assert "openai_api_key" not in targets
    assert "litellm_provider_key" not in targets
    groq_target = targets["freellm_provider_groq_key"]
    assert groq_target["path"] == (
        tmp_path / "freellm-provider-keys" / "groq.key"
    ).resolve()
    assert groq_target["fieldLabel"] == "Groq API-Key"
    assert groq_target["maxBytes"] == 8192

    openrouter_target = targets["openrouter_api_key"]
    assert openrouter_target["path"] == (tmp_path / "openrouter_api_key.txt").resolve()
    assert openrouter_target["fieldLabel"] == "OpenRouter API-Key"
    assert openrouter_target["maxBytes"] == 8192

    sovereign_n8n_target = targets["n8n_sovereign_api_key"]
    assert sovereign_n8n_target["path"] == (
        tmp_path / "n8n_sovereign_api_key.txt"
    ).resolve()
    assert sovereign_n8n_target["fieldLabel"] == "n8n Public API-Key für Sovereign Studio"
    assert sovereign_n8n_target["maxBytes"] == 8192
    assert sovereign_n8n_target["kind"] == "root_owned_credential"
    assert sovereign_n8n_target["ownerUid"] == 0
    assert sovereign_n8n_target["ownerGid"] == 0

    aurion_n8n_target = targets["n8n_aurion_api_key"]
    assert aurion_n8n_target["path"] == (tmp_path / "n8n_aurion_api_key.txt").resolve()
    assert aurion_n8n_target["fieldLabel"] == "n8n Public API-Key für Echoes of Aurion"
    assert aurion_n8n_target["maxBytes"] == 8192
    assert aurion_n8n_target["kind"] == "root_owned_credential"
    assert aurion_n8n_target["ownerUid"] == 0
    assert aurion_n8n_target["ownerGid"] == 0

    revolver_target = targets["revolver_provider_key"]
    assert revolver_target["path"] == (tmp_path / "revolver_provider_key.txt").resolve()
    assert revolver_target["label"] == "Einmaliger Free-Revolver Provider-Zugang"
    assert revolver_target["fieldLabel"] == "Free-Provider API-Key"
    assert revolver_target["maxBytes"] == 8192

    notion_target = targets["notion_integration_token"]
    assert notion_target["path"] == (tmp_path / "notion_integration_token.txt").resolve()
    assert notion_target["fieldLabel"] == "Notion Integration Token"
    assert notion_target["maxBytes"] == 8192
    assert notion_target["kind"] == "credential"

    rights_target = targets["hf_publication_rights"]
    assert rights_target["path"] == (tmp_path / "hf_publication_rights.json").resolve()
    assert rights_target["fieldLabel"] == "Exaktes HF-Publikationsrechte-JSON-Receipt"
    assert rights_target["maxBytes"] == 64000
    assert rights_target["kind"] == "approval_receipt"

    publish_target = targets["hf_cag_staging_publish_request"]
    assert publish_target["path"] == (tmp_path / "hf_cag_staging_publish.action").resolve()
    assert publish_target["fieldLabel"] == "Zum Publizieren exakt PUBLISH eingeben"
    assert publish_target["maxBytes"] == 16
    assert publish_target["kind"] == "action_confirmation"

    learning_target = targets["proven_learning_confirmation"]
    assert learning_target["path"] == (tmp_path / "proven_learning_confirmation.txt").resolve()
    assert learning_target["fieldLabel"] == "Exakten 64-stelligen Plan-Hash eingeben"
    assert learning_target["maxBytes"] == 80
    assert learning_target["kind"] == "approval_receipt"


def test_fixed_publish_action_target_cannot_be_overridden(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_INPUT_ROOT", str(tmp_path))
    monkeypatch.setenv(
        "SOVEREIGN_OWNER_INPUT_TARGETS_JSON",
        '{"hf_cag_staging_publish_request":{"path":"/opt/sovereign-owner-managed/other.txt","kind":"credential"}}',
    )

    with pytest.raises(RuntimeError, match="fixed action target"):
        runtime._target_map()


def test_atomic_write_is_bounded_mode_0600_and_leaves_no_temporary_file(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_INPUT_ROOT", str(tmp_path))
    target = runtime._target_map()["openrouter_api_key"]

    runtime._atomic_write(target, "one-time-provider-value")

    path = tmp_path / "openrouter_api_key.txt"
    assert path.read_text("utf-8") == "one-time-provider-value"
    assert os.stat(path).st_mode & 0o777 == 0o600
    assert list(tmp_path.glob(".*.tmp")) == []


def test_atomic_write_rejects_empty_and_oversized_values(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_INPUT_ROOT", str(tmp_path))
    target = runtime._target_map()["openrouter_api_key"]

    with pytest.raises(ValueError, match="fehlt"):
        runtime._atomic_write(target, "")
    with pytest.raises(ValueError, match="überschreitet"):
        runtime._atomic_write({**target, "maxBytes": 3}, "four")


def test_n8n_root_owned_target_is_written_as_regular_0600_file(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_INPUT_ROOT", str(tmp_path))
    monkeypatch.setattr(os, "geteuid", lambda: 0)
    chown_calls: list[tuple[int, int]] = []
    monkeypatch.setattr(
        os,
        "fchown",
        lambda _descriptor, uid, gid: chown_calls.append((uid, gid)),
    )
    real_fstat = os.fstat

    def root_owned_fstat(descriptor):
        observed = real_fstat(descriptor)
        return types.SimpleNamespace(
            st_uid=0,
            st_gid=0,
            st_mode=observed.st_mode,
            st_size=observed.st_size,
        )

    monkeypatch.setattr(os, "fstat", root_owned_fstat)
    real_lstat = os.lstat

    def root_owned_lstat(path):
        observed = real_lstat(path)
        return types.SimpleNamespace(
            st_uid=0,
            st_gid=0,
            st_mode=observed.st_mode,
            st_size=observed.st_size,
        )

    monkeypatch.setattr(os, "lstat", root_owned_lstat)
    target = runtime._target_map()["n8n_sovereign_api_key"]

    runtime._atomic_write(target, "test-n8n-key-material")

    path = tmp_path / "n8n_sovereign_api_key.txt"
    assert path.is_file()
    assert not path.is_symlink()
    assert os.stat(path).st_mode & 0o777 == 0o600
    assert chown_calls == [(0, 0)]
    assert list(tmp_path.glob(".*.tmp")) == []


def test_n8n_root_owned_target_rejects_final_ownership_mismatch(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_INPUT_ROOT", str(tmp_path))
    monkeypatch.setattr(os, "geteuid", lambda: 0)
    monkeypatch.setattr(os, "fchown", lambda _descriptor, _uid, _gid: None)
    real_fstat = os.fstat
    real_lstat = os.lstat
    target_path = tmp_path / "n8n_sovereign_api_key.txt"

    def root_owned_fstat(descriptor):
        observed = real_fstat(descriptor)
        return types.SimpleNamespace(
            st_uid=0,
            st_gid=0,
            st_mode=observed.st_mode,
            st_size=observed.st_size,
        )

    def non_root_final_lstat(path):
        observed = real_lstat(path)
        if Path(path) == target_path:
            return types.SimpleNamespace(
                st_uid=1000,
                st_gid=0,
                st_mode=observed.st_mode,
                st_size=observed.st_size,
            )
        return observed

    monkeypatch.setattr(os, "fstat", root_owned_fstat)
    monkeypatch.setattr(os, "lstat", non_root_final_lstat)
    target = runtime._target_map()["n8n_sovereign_api_key"]

    with pytest.raises(ValueError, match="finalen Root-Eigentümer-Vertrag"):
        runtime._atomic_write(target, "test-n8n-key-material")

    assert not target_path.exists()


def test_n8n_root_owned_target_fails_closed_without_root(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_INPUT_ROOT", str(tmp_path))
    monkeypatch.setattr(os, "geteuid", lambda: 1000)
    target = runtime._target_map()["n8n_aurion_api_key"]

    with pytest.raises(ValueError, match="Root-Eigentümerwechsel"):
        runtime._atomic_write(target, "test-n8n-key-material")

    assert not (tmp_path / "n8n_aurion_api_key.txt").exists()


def test_n8n_root_owned_target_rejects_existing_symlink(
    monkeypatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_INPUT_ROOT", str(tmp_path))
    monkeypatch.setattr(os, "geteuid", lambda: 0)
    backing = tmp_path / "backing.txt"
    backing.write_text("unchanged", encoding="utf-8")
    target_path = tmp_path / "n8n_sovereign_api_key.txt"
    target_path.symlink_to(backing)
    target = runtime._target_map()["n8n_sovereign_api_key"]

    with pytest.raises(ValueError, match="Symlink"):
        runtime._atomic_write(target, "test-n8n-key-material")

    assert target_path.is_symlink()
    assert backing.read_text("utf-8") == "unchanged"


def test_agents_sdk_fails_closed_without_explicit_direct_route_run_config() -> None:
    class NeverCalledRunner:
        @staticmethod
        async def run(agent, prompt, *, run_config, max_turns):
            raise AssertionError("provider execution must not start")

    with pytest.raises(swarm_runtime.SwarmExecutionError) as captured:
        asyncio.run(
            swarm_runtime._run_stage(
                NeverCalledRunner,
                "agent",
                "prompt",
                stage="test",
            )
        )
    assert captured.value.family == "AGENTS_DIRECT_ROUTE_REQUIRED"
    assert captured.value.next_action == "RESOLVE_DATABASE_OPENROUTER_OR_FREELLM_ROUTE"


def test_agents_sdk_runner_receives_explicit_direct_route_run_config() -> None:
    captured: dict[str, object] = {}
    direct_run_config = object()

    class CapturingRunner:
        @staticmethod
        async def run(agent, prompt, *, run_config, max_turns):
            captured["agent"] = agent
            captured["prompt"] = prompt
            captured["run_config"] = run_config
            captured["max_turns"] = max_turns
            return "ok"

    result = asyncio.run(
        swarm_runtime._run_stage(
            CapturingRunner,
            "agent",
            "prompt",
            stage="test",
            run_config=direct_run_config,
            transport="openrouter",
        )
    )

    assert result == "ok"
    assert captured == {
        "agent": "agent",
        "prompt": "prompt",
        "run_config": direct_run_config,
        "max_turns": 1,
    }


def test_agents_sdk_resolves_read_only_completion_without_draft_pr() -> None:
    read_only = swarm_runtime.JudgeVerdict(
        loop=2,
        verdict="accepted",
        blockers=[],
        accepted_evidence=["runtime evidence complete"],
        rejected_claims=[],
        required_next_actions=[],
        draft_pr_ready=False,
        mission_complete=True,
        human_approval_required=False,
    )
    draft_pr = read_only.model_copy(update={
        "draft_pr_ready": True,
        "mission_complete": False,
    })
    blocked = read_only.model_copy(update={"blockers": ["missing evidence"]})

    assert swarm_runtime._resolved_swarm_status(read_only) == (True, "COMPLETED")
    assert swarm_runtime._resolved_swarm_status(draft_pr) == (True, "READY_FOR_DRAFT_PR")
    assert swarm_runtime._resolved_swarm_status(blocked) == (False, "BLOCKED")


def test_raw_payment_card_numbers_are_rejected_but_provider_tokens_are_not() -> None:
    assert runtime._contains_payment_card_number("4242 4242 4242 4242") is True
    assert runtime._contains_payment_card_bytes(b"4242 4242 4242 4242") is True
    assert runtime._contains_payment_card_number("tok_provider_9f42b1d0") is False
    assert runtime._contains_payment_card_bytes(b"tok_provider_9f42b1d0") is False
    assert runtime._comment_is_safe("Bitte für den Agents-SDK-Lauf verwenden.") is True
    assert runtime._comment_is_safe("Karte 4242 4242 4242 4242") is False
    jwt_shaped = "eyJ" + ("a" * 16) + "." + ("b" * 20) + "." + ("c" * 24)
    assert runtime._comment_is_safe(jwt_shaped) is False
    assert runtime._comment_is_safe("ghp_abcdefghijklmnopqrstuvwxyz123456") is False


def test_only_explicitly_configured_owner_matches(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_ADMIN_ID", "owner-id")
    monkeypatch.delenv("SOVEREIGN_OWNER_ADMIN_EMAIL", raising=False)
    assert runtime._owner_matches({"id": "owner-id", "role": "user"}) is True
    assert runtime._owner_matches({"id": "other", "role": "superadmin"}) is False

    monkeypatch.delenv("SOVEREIGN_OWNER_ADMIN_ID", raising=False)
    monkeypatch.setenv("SOVEREIGN_OWNER_ADMIN_EMAIL", "owner@example.test")
    assert runtime._owner_matches({"email": "OWNER@example.test", "role": "user"}) is True

    monkeypatch.delenv("SOVEREIGN_OWNER_ADMIN_EMAIL", raising=False)
    assert runtime._owner_matches({"role": "superadmin"}) is False
    assert runtime._owner_matches({"role": "admin"}) is False


def test_owner_page_keeps_value_out_of_storage_and_clears_transport_field() -> None:
    page = runtime._OWNER_PAGE

    assert 'id="yesButton"' in page
    assert 'id="noButton"' in page
    assert 'id="comment"' in page
    assert 'id="protectedValue" type="password"' in page
    assert "localStorage" not in page
    assert "sessionStorage" not in page
    assert "application/octet-stream" in page
    assert "new TextEncoder().encode" in page
    assert "encoded.fill(0)" in page
    assert "JSON.stringify" not in page
    assert "byId('protectedValue').value=''" in page
    assert "cache:'no-store'" in page
    assert "new URLSearchParams(window.location.search).get('request_id')" in page
    assert "requests.find(item=>item.id===requestedId)" in page
    assert "credentials:'same-origin'" in page
    assert "mode:'same-origin'" in page
    assert "redirect:'error'" in page
    assert "HTTPS-Übertragung nicht bestätigt" in page
    assert "current.targetKind==='action_confirmation'" in page
    assert "Ja – Aktion ausführen" in page
    assert "Aktion bestätigt und ausgeführt." in page


def test_owner_resolution_conflict_preserves_failed_instead_of_projecting_expired() -> None:
    failed = runtime._owner_resolution_conflict({
        "status": "failed",
        "result_code": "target_update_failed",
    })
    expired = runtime._owner_resolution_conflict({
        "status": "expired",
        "result_code": "expired",
    })

    assert failed == {
        "error": "Anfrage ist fehlgeschlagen; das geschützte Ziel wurde nicht aktualisiert",
        "status": "failed",
        "resultCode": "target_update_failed",
    }
    assert expired == {"error": "Anfrage ist abgelaufen", "status": "expired"}
    assert failed["status"] != expired["status"]


def test_neuro_credential_uses_the_existing_protected_file_store(monkeypatch, tmp_path):
    monkeypatch.setenv("SOVEREIGN_OWNER_INPUT_ROOT", str(tmp_path))
    target = runtime._target_map()["neuro_openai_api_key"]
    assert target["kind"] == "credential"
    assert target["id"] not in runtime.DIRECT_UPLOAD_TARGET_IDS
    assert target["path"] == tmp_path / "neuro_openai_api_key.txt"
    runtime._atomic_write(target, "fixture-only-value")
    assert target["path"].read_text() == "fixture-only-value"
    assert target["path"].stat().st_mode & 0o777 == 0o600


def test_neuro_target_cannot_be_redirected_to_an_existing_provider(monkeypatch, tmp_path):
    import json

    monkeypatch.setenv("SOVEREIGN_OWNER_INPUT_ROOT", str(tmp_path))
    monkeypatch.setenv("SOVEREIGN_OWNER_INPUT_TARGETS_JSON", json.dumps({
        "neuro_openai_api_key": {"path": str(tmp_path / "openrouter_api_key.txt")},
    }))
    with pytest.raises(RuntimeError, match="fixed credential target"):
        runtime._target_map()


def test_neuro_credential_http_lifecycle_with_disposable_postgres(monkeypatch, tmp_path):
    from functools import wraps
    from uuid import uuid4

    from flask import Flask, g, request
    import psycopg2
    from psycopg2 import extras, sql

    dsn = os.getenv("SOVEREIGN_RUNTIME_TEST_DSN")
    if not dsn:
        pytest.skip("Requires the disposable PostgreSQL service used in backend CI")
    schema = "owner_input_test_" + uuid4().hex
    owner, other = str(uuid4()), str(uuid4())
    storage = tmp_path / "protected"
    monkeypatch.setenv("SOVEREIGN_OWNER_INPUT_ROOT", str(storage))
    monkeypatch.setenv("SOVEREIGN_OWNER_ADMIN_ID", owner)
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "fixture-bridge")
    monkeypatch.delenv("SOVEREIGN_OWNER_INPUT_TARGETS_JSON", raising=False)

    def connection():
        return psycopg2.connect(dsn, options="-c search_path=" + schema, cursor_factory=extras.RealDictCursor)

    def fixture_authenticate(handler):
        """Authentication boundary double. The production Owner check still runs."""
        @wraps(handler)
        def authenticated(*args, **kwargs):
            identity = request.headers.get("X-Test-Admin")
            if identity not in {owner, other}:
                return {"error": "unauthenticated fixture"}, 401
            g.admin = {"id": identity}
            return handler(*args, **kwargs)
        return authenticated

    control = psycopg2.connect(dsn)
    try:
        with control, control.cursor() as cursor:
            cursor.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
        with connection() as db, db.cursor() as cursor:
            cursor.execute((BACKEND_ROOT / "migrations/017_owner_input_requests.sql").read_text())
        app = Flask(__name__)
        runtime.register_owner_input_routes(
            app, require_admin=fixture_authenticate, get_connection=connection,
            get_current_admin=lambda: g.get("admin"),
        )
        client = app.test_client()
        internal = "/api/internal/owner-input/requests"
        bridge = {"X-Sovereign-Owner-Request-Key": "fixture-bridge"}
        request_data = {"targetId": "neuro_openai_api_key", "fieldLabel": "Untrusted label"}
        assert client.post(internal, json=request_data).status_code == 401
        created = client.post(internal, json=request_data, headers=bridge)
        assert created.status_code == 201
        metadata = created.json["request"]
        assert metadata["fieldLabel"] == "Neuro OpenAI API-Key"
        assert "directUpload" not in metadata
        assert not storage.exists()

        request_id = metadata["id"]
        resolve = f"/api/admin/owner-input/requests/{request_id}/resolve?decision=yes"
        protected_value = b"fixture-protected-value"
        assert client.post(resolve, data=protected_value).status_code == 401
        assert client.post(resolve, data=protected_value, headers={"X-Test-Admin": other}).status_code == 403
        assert not storage.exists()

        owner_headers = {"X-Test-Admin": owner, "Content-Type": "application/octet-stream"}
        accepted = client.post(resolve, data=protected_value, headers=owner_headers)
        assert accepted.status_code == 200
        assert accepted.json["protectedValueReturned"] is False
        assert protected_value not in accepted.data
        assert client.post(resolve, data=b"another-fixture-value", headers=owner_headers).status_code == 409
        readback = client.get(f"{internal}/{request_id}", headers=bridge)
        assert readback.json["request"]["status"] == "consumed"
        assert "no-store" in readback.headers["Cache-Control"]
        assert protected_value not in readback.data
        saved_key = storage / "neuro_openai_api_key.txt"
        assert saved_key.read_bytes() == protected_value
        assert saved_key.stat().st_mode & 0o777 == 0o600
    finally:
        with control, control.cursor() as cursor:
            cursor.execute(sql.SQL("DROP SCHEMA IF EXISTS {} CASCADE").format(sql.Identifier(schema)))
        control.close()
