from __future__ import annotations

from typing import Any

import pytest

from owner_input_client import ControllerRuntimeClient, OwnerInputClient, ProviderRuntimeClient


class FakeResponse:
    def __init__(self, status_code: int, payload: dict[str, Any]) -> None:
        self.status_code = status_code
        self._payload = payload

    def json(self) -> dict[str, Any]:
        return self._payload


class FakeSession:
    def __init__(self, responses: list[FakeResponse]) -> None:
        self.responses = list(responses)
        self.calls: list[dict[str, Any]] = []

    def request(self, method, url, headers=None, json=None, timeout=None):
        self.calls.append({
            "method": method,
            "url": url,
            "headers": headers,
            "json": json,
            "timeout": timeout,
        })
        if not self.responses:
            raise AssertionError("Unexpected request")
        return self.responses.pop(0)


@pytest.mark.parametrize("target_id", ["openai_api_key", "neuro_openai_api_key"])
def test_create_request_sends_openai_target_and_no_protected_value(monkeypatch, target_id) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    monkeypatch.setenv("SOVEREIGN_BACKEND_PUBLIC_URL", "https://sovereign-backend.arelorian.de")
    session = FakeSession([
        FakeResponse(201, {
            "ok": True,
            "request": {
                "id": "11111111-1111-4111-8111-111111111111",
                "targetId": target_id,
                "status": "pending",
            },
        })
    ])
    client = OwnerInputClient(session=session)

    result = client.create_request(
        target_id=target_id,
        title="OpenAI Agents SDK benötigt Zugang",
        reason="Der bestätigte Serverlauf kann ohne OpenAI-Zugang nicht fortgesetzt werden.",
    )

    call = session.calls[0]
    assert call["url"] == "http://backend:8787/api/internal/owner-input/requests"
    assert call["headers"]["X-Sovereign-Owner-Request-Key"] == "bridge-key"
    assert call["json"]["targetId"] == target_id
    assert "protectedValue" not in call["json"]
    assert "secret" not in " ".join(call["json"].keys()).lower()
    assert result["llm_can_receive_protected_value"] is False
    assert result["protected_value_transport"] == "owner_ui_only"
    assert result["owner_url"] == (
        "https://sovereign-backend.arelorian.de/owner-approvals"
        "?request_id=11111111-1111-4111-8111-111111111111"
    )


def test_create_request_rejects_retired_litellm_provider_target(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    session = FakeSession([])
    client = OwnerInputClient(session=session)

    with pytest.raises(ValueError, match="nicht allowlistet"):
        client.create_request(
            target_id="litellm_provider_key",
            title="Legacy Providerzugang",
            reason="Der ersetzte LiteLLM-Pfad darf nicht reaktiviert werden.",
        )
    assert session.calls == []


def test_create_request_allows_openrouter_target_without_exposing_key(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    request_id = "55555555-5555-4555-8555-555555555555"
    session = FakeSession([
        FakeResponse(201, {
            "ok": True,
            "request": {
                "id": request_id,
                "targetId": "openrouter_api_key",
                "status": "pending",
            },
        })
    ])
    client = OwnerInputClient(session=session)

    result = client.create_request(
        target_id="openrouter_api_key",
        title="OpenRouter Paid-Route aktivieren",
        reason="Der direkte Paid-Pfad benötigt eine geschützte Owner-Eingabe.",
    )

    call = session.calls[0]
    assert call["json"]["targetId"] == "openrouter_api_key"
    assert call["json"]["fieldLabel"] == "OpenRouter API-Key für bezahlte Modelle"
    assert "protectedValue" not in call["json"]
    assert result["llm_can_receive_protected_value"] is False


def test_create_request_allows_notion_target_without_exposing_protected_value(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    request_id = "88888888-8888-4888-8888-888888888888"
    session = FakeSession([
        FakeResponse(201, {
            "ok": True,
            "request": {
                "id": request_id,
                "targetId": "notion_integration_token",
                "status": "pending",
            },
        })
    ])
    client = OwnerInputClient(session=session)

    result = client.create_request(
        target_id="notion_integration_token",
        title="Notion Evidence Sync aktivieren",
        reason="Der Observatory-Sync benötigt eine geschützte Owner-Eingabe.",
    )

    call = session.calls[0]
    assert call["json"]["targetId"] == "notion_integration_token"
    assert call["json"]["fieldLabel"] == "Notion Integration Token"
    assert "protectedValue" not in call["json"]
    assert result["llm_can_receive_protected_value"] is False
    assert result["protected_value_transport"] == "owner_ui_only"


def test_create_request_allows_wolfram_cag_target_without_exposing_key(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    request_id = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
    session = FakeSession([
        FakeResponse(201, {
            "ok": True,
            "request": {
                "id": request_id,
                "targetId": "wolfram_cag_api_key",
                "status": "pending",
            },
        })
    ])
    client = OwnerInputClient(session=session)

    result = client.create_request(
        target_id="wolfram_cag_api_key",
        title="Wolfram CAG Live-Activation",
        reason="Die CAG-Canary-Lane benötigt eine geschützte Owner-Eingabe.",
    )

    call = session.calls[0]
    assert call["json"]["targetId"] == "wolfram_cag_api_key"
    assert call["json"]["fieldLabel"] == "Wolfram CAG API-Key"
    assert "protectedValue" not in call["json"]
    assert result["llm_can_receive_protected_value"] is False
    assert result["protected_value_transport"] == "owner_ui_only"


def test_create_request_allows_hf_publication_rights_receipt_without_exposing_value(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    request_id = "99999999-9999-4999-8999-999999999999"
    session = FakeSession([
        FakeResponse(201, {
            "ok": True,
            "request": {
                "id": request_id,
                "targetId": "hf_publication_rights",
                "status": "pending",
            },
        })
    ])
    client = OwnerInputClient(session=session)

    result = client.create_request(
        target_id="hf_publication_rights",
        title="HF-Staging-Publikationsrechte binden",
        reason="Der Evidence-Observatory-Publisher benötigt ein exaktes Owner-Rechte-Receipt.",
    )

    call = session.calls[0]
    assert call["json"]["targetId"] == "hf_publication_rights"
    assert call["json"]["fieldLabel"] == "HF-Publikationsrechte JSON-Receipt"
    assert "protectedValue" not in call["json"]
    assert result["llm_can_receive_protected_value"] is False
    assert result["protected_value_transport"] == "owner_ui_only"


def test_create_request_allows_hf_cag_publish_action_without_payload_in_mcp(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    request_id = "abababab-abab-4bab-8bab-abababababab"
    session = FakeSession([
        FakeResponse(201, {
            "ok": True,
            "request": {
                "id": request_id,
                "targetId": "hf_cag_staging_publish_request",
                "status": "pending",
                "targetKind": "action_confirmation",
            },
        })
    ])
    client = OwnerInputClient(session=session)

    result = client.create_request(
        target_id="hf_cag_staging_publish_request",
        title="CAG benchmark nach HF Staging publizieren",
        reason="Die Owner-Aktion darf ausschließlich über die geschützte Backend-Oberfläche bestätigt werden.",
    )

    call = session.calls[0]
    assert call["json"]["targetId"] == "hf_cag_staging_publish_request"
    assert call["json"]["fieldLabel"] == "Zum Publizieren exakt PUBLISH eingeben"
    assert "PUBLISH" not in str(call["json"].get("reason") or "")
    assert "protectedValue" not in call["json"]
    assert result["llm_can_receive_protected_value"] is False
    assert result["protected_value_transport"] == "owner_ui_only"


def test_create_request_rejects_retired_github_personal_access_target(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    session = FakeSession([])
    client = OwnerInputClient(session=session)

    with pytest.raises(ValueError, match="Owner-Ziel ist nicht allowlistet"):
        client.create_request(
            target_id="github_pat",
            title="GitHub-Zugang für MCP und Broker aktualisieren",
            reason="Persistente GitHub-API-Credentials sind im Owner-Input-Pfad retired.",
        )

    assert session.calls == []


def test_create_request_separates_openrouter_free_and_management_targets(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    session = FakeSession([
        FakeResponse(201, {
            "ok": True,
            "request": {
                "id": "66666666-6666-4666-8666-666666666666",
                "targetId": "openrouter_free_api_key",
                "status": "pending",
            },
        }),
        FakeResponse(201, {
            "ok": True,
            "request": {
                "id": "77777777-7777-4777-8777-777777777777",
                "targetId": "openrouter_management_api_key",
                "status": "pending",
            },
        }),
    ])
    client = OwnerInputClient(session=session)

    free_request = client.create_request(
        target_id="openrouter_free_api_key",
        title="OpenRouter Free-Ausführung",
        reason="Nur kostenlose Modellanfragen.",
    )
    management_request = client.create_request(
        target_id="openrouter_management_api_key",
        title="OpenRouter Keyverwaltung",
        reason="Nur Erstellen, Rotieren und Sperren von Ausführungsschlüsseln.",
    )

    assert session.calls[0]["json"]["targetId"] == "openrouter_free_api_key"
    assert session.calls[0]["json"]["fieldLabel"] == (
        "OpenRouter API-Key nur für kostenlose Modelle"
    )
    assert session.calls[1]["json"]["targetId"] == (
        "openrouter_management_api_key"
    )
    assert session.calls[1]["json"]["fieldLabel"] == (
        "OpenRouter Management API Key"
    )
    assert free_request["llm_can_receive_protected_value"] is False
    assert management_request["llm_can_receive_protected_value"] is False


@pytest.mark.parametrize(
    ("target_id", "field_label", "request_id"),
    (
        (
            "n8n_sovereign_api_key",
            "n8n Public API-Key für Sovereign Studio",
            "88888888-8888-4888-8888-888888888888",
        ),
        (
            "n8n_aurion_api_key",
            "n8n Public API-Key für Echoes of Aurion",
            "99999999-9999-4999-8999-999999999999",
        ),
    ),
)
def test_create_request_allows_separate_n8n_keys_without_secret_transport(
    monkeypatch,
    target_id: str,
    field_label: str,
    request_id: str,
) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    session = FakeSession([
        FakeResponse(201, {
            "ok": True,
            "request": {
                "id": request_id,
                "targetId": target_id,
                "status": "pending",
            },
        })
    ])
    client = OwnerInputClient(session=session)

    result = client.create_request(
        target_id=target_id,
        title="n8n Public API-Zugang hinterlegen",
        reason="Der getrennte n8n-Projektoperator benötigt einen Owner-geschützten Dateizugang.",
    )

    call = session.calls[0]
    assert call["json"]["targetId"] == target_id
    assert call["json"]["fieldLabel"] == field_label
    assert "protectedValue" not in call["json"]
    assert set(call["json"]) == {
        "targetId", "title", "reason", "fieldLabel", "expiresInSeconds"
    }
    assert result["llm_can_receive_protected_value"] is False
    assert result["protected_value_transport"] == "owner_ui_only"


def test_generic_provider_activation_is_retired_without_network(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    session = FakeSession([])
    client = OwnerInputClient(session=session)

    result = client.activate_provider_route(
        route_id="legacy-route",
        owner_request_id="44444444-4444-4444-8444-444444444444",
    )

    assert result["status"] == "RETIRED"
    assert result["blocker"] == "legacy_litellm_runtime_retired"
    assert result["replacement"] == "ProviderRuntimeClient.openrouter_activate"
    assert result["protected_values_returned"] is False
    assert session.calls == []


def test_status_returns_metadata_only(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_PUBLIC_URL", "https://sovereign-backend.arelorian.de")
    request_id = "22222222-2222-4222-8222-222222222222"
    session = FakeSession([
        FakeResponse(200, {
            "ok": True,
            "request": {"id": request_id, "status": "consumed", "resultCode": "target_updated"},
        })
    ])
    client = OwnerInputClient(session=session)

    result = client.status(request_id)

    assert result["protected_value_returned"] is False
    assert "protectedValue" not in result["request"]
    assert result["owner_url"] == (
        "https://sovereign-backend.arelorian.de/owner-approvals"
        f"?request_id={request_id}"
    )
    assert session.calls[0]["method"] == "GET"


def test_rejects_non_https_public_owner_origin(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_PUBLIC_URL", "http://sovereign-backend.arelorian.de")

    with pytest.raises(RuntimeError, match="sichere HTTPS-Origin"):
        OwnerInputClient(session=FakeSession([]))


def test_proven_learning_plan_and_apply_use_private_backend_only(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    request_id = "33333333-3333-4333-8333-333333333333"
    digest = "a" * 64
    record = {"title": "Verified pattern"}
    session = FakeSession([
        FakeResponse(200, {
            "ok": True,
            "status": "PROVEN_LEARNING_PLAN_READY",
            "confirmationSha256": digest,
            "record": record,
        }),
        FakeResponse(200, {
            "ok": True,
            "status": "PROVEN_LEARNING_PATTERN_STORED",
            "candidateId": "pattern-1",
        }),
    ])
    client = OwnerInputClient(session=session)

    plan = client.plan_proven_learning(record)
    applied = client.apply_proven_learning(
        request_id=request_id,
        confirmation_sha256=digest,
        record=record,
    )

    assert plan["status"] == "PROVEN_LEARNING_PLAN_READY"
    assert applied["status"] == "PROVEN_LEARNING_PATTERN_STORED"
    assert session.calls[0]["url"] == "http://backend:8787/api/internal/proven-learning/plan"
    assert session.calls[1]["url"] == "http://backend:8787/api/internal/proven-learning/apply"
    assert session.calls[1]["json"] == {
        "requestId": request_id,
        "confirmationSha256": digest,
        "record": record,
    }
    assert session.calls[1]["timeout"] == 120


def test_client_requires_private_bridge_key(monkeypatch) -> None:
    monkeypatch.delenv("SOVEREIGN_OWNER_REQUEST_KEY", raising=False)
    client = OwnerInputClient(session=FakeSession([]))

    with pytest.raises(RuntimeError, match="nicht konfiguriert"):
        client.create_request(target_id="openai_api_key", title="Titel", reason="Begründung")


def test_controller_start_sends_bounded_non_secret_mission(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    session = FakeSession([
        FakeResponse(202, {
            "runtime": "openai-agents-sdk",
            "runId": "run-11111111111111111111111111111111",
            "status": "WAITING_FOR_OWNER",
        })
    ])
    client = ControllerRuntimeClient(session=session)

    result = client.start_run("Prüfe die Agents-SDK-Runtime.", "Canary ohne Secrets.")

    call = session.calls[0]
    assert call["method"] == "POST"
    assert call["url"] == "http://backend:8787/api/internal/controller/runs"
    assert call["json"] == {
        "mission": "Prüfe die Agents-SDK-Runtime.",
        "evidence": "Canary ohne Secrets.",
        "mode": "paid",
        "intentMode": "auto",
    }
    assert call["timeout"] == 1200
    assert result["runtime"] == "openai-agents-sdk"
    assert result["mutationPerformed"] is True
    assert result["observedEffect"] == "controller-run-persisted"
    assert result["readbackVerified"] is True
    assert result["persistedRunId"] == "run-11111111111111111111111111111111"


def test_controller_start_can_explicitly_select_free_mode(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    session = FakeSession([
        FakeResponse(200, {
            "runtime": "openai-agents-sdk",
            "runId": "run-22222222222222222222222222222222",
            "status": "COMPLETED",
            "requestedMode": "free",
        })
    ])
    client = ControllerRuntimeClient(session=session)

    result = client.start_run(
        "Prüfe den direkten FreeLLM-Livepfad.",
        "Zwei direkte Provider-Canaries sind bestätigt.",
        mode="free",
    )

    call = session.calls[0]
    assert call["json"] == {
        "mission": "Prüfe den direkten FreeLLM-Livepfad.",
        "evidence": "Zwei direkte Provider-Canaries sind bestätigt.",
        "mode": "free",
        "intentMode": "auto",
    }
    assert result["requestedMode"] == "free"


def test_controller_start_forwards_explicit_repository_intent(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    session = FakeSession([FakeResponse(200, {"ok": True, "status": "COMPLETED"})])
    client = ControllerRuntimeClient(session=session)

    client.start_run(
        "Patch the isolated repository workspace.",
        mode="free",
        intent_mode="repository_execution",
    )

    assert session.calls[0]["json"]["intentMode"] == "repository_execution"


def test_controller_start_rejects_invalid_intent_before_network(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    session = FakeSession([])
    client = ControllerRuntimeClient(session=session)

    with pytest.raises(ValueError, match="intent_mode ist ungültig"):
        client.start_run("Prüfe die Runtime.", mode="free", intent_mode="guess")
    assert session.calls == []


def test_controller_start_rejects_unsupported_mode_before_network(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    session = FakeSession([])
    client = ControllerRuntimeClient(session=session)

    with pytest.raises(ValueError, match="paid oder free"):
        client.start_run("Prüfe die Runtime.", mode="auto")
    assert session.calls == []


def test_controller_start_rejects_secret_shaped_input_before_network(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    session = FakeSession([])
    client = ControllerRuntimeClient(session=session)

    with pytest.raises(ValueError, match="Secret-förmiger"):
        client.start_run("Nutze sk-proj-x")
    assert session.calls == []


def test_controller_fleet_verdict_preview_is_read_only_and_forwards_evidence(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    task = {
        "taskId": "task-verdict",
        "sourceType": "pr",
        "sourceId": "7",
        "expectedBaseRevision": "a" * 40,
        "expectedHeadRevision": "b" * 40,
        "independenceProven": True,
    }
    session = FakeSession([
        FakeResponse(200, {
            "ok": True,
            "status": "FLEET_VERDICT_PREVIEW",
            "readOnly": True,
            "mutationPerformed": False,
            "verdict": {"status": "REVIEW_WAITING"},
        })
    ])
    client = ControllerRuntimeClient(session=session)

    result = client.fleet_verdict_preview({
        "task": task,
        "observedBaseRevision": "a" * 40,
        "observedHeadRevision": "b" * 40,
        "workspaceHeadRevision": "b" * 40,
        "checkReceipts": [],
        "reviewReceipts": [],
        "crossTaskReceipts": [],
    })

    call = session.calls[0]
    assert call["method"] == "POST"
    assert call["url"] == "http://backend:8787/api/internal/controller/fleet/verdict-preview"
    assert call["json"]["task"] == task
    assert result["status"] == "FLEET_VERDICT_PREVIEW"
    assert result["readOnly"] is True
    assert result["mutationPerformed"] is False
    assert result["protected_values_returned"] is False


def test_controller_external_event_uses_idempotent_owner_bridge_contract(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    session = FakeSession([
        FakeResponse(201, {
            "ok": True,
            "event": {
                "eventId": "event-external-1234",
                "created": True,
                "runStateChanged": False,
            },
        })
    ])
    client = ControllerRuntimeClient(session=session)
    run_id = "run-11111111111111111111111111111111"

    result = client.record_external_event(
        run_id,
        source="github",
        external_identity="workflow:29648652001",
        event_type="workflow_completed",
        summary="Exact-head workflow completed.",
        payload={"headSha": "a" * 40, "conclusion": "success"},
    )

    call = session.calls[0]
    assert call["method"] == "POST"
    assert call["url"] == (
        "http://backend:8787/api/internal/controller/runs/"
        f"{run_id}/events/external"
    )
    assert call["json"]["source"] == "github"
    assert call["json"]["externalIdentity"] == "workflow:29648652001"
    assert call["timeout"] == 30
    assert result["status"] == "CONTROLLER_EXTERNAL_EVENT_RECORDED"
    assert result["mutationPerformed"] is True
    assert result["observedEffect"] == "controller-event-persisted"
    assert result["readbackVerified"] is True
    assert result["persistedRunId"] == run_id
    assert result["persistedEventId"] == "event-external-1234"
    assert result["protected_values_returned"] is False


def test_controller_resume_projects_persisted_run_effect(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    run_id = "run-11111111111111111111111111111111"
    resume_evidence_id = "evidence-" + "a" * 32
    session = FakeSession([
        FakeResponse(202, {
            "ok": True,
            "run": {"run_id": run_id, "status": "RUNNING"},
            "resumed": True,
            "resumeClaimEvidenceId": resume_evidence_id,
        })
    ])
    client = ControllerRuntimeClient(session=session)

    result = client.resume_run(run_id, evidence="Verified recovery evidence.")

    assert result["mutationPerformed"] is True
    assert result["observedEffect"] == "controller-resume-claim-persisted"
    assert result["readbackVerified"] is True
    assert result["persistedRunId"] == run_id
    assert result["persistedEvidenceId"] == resume_evidence_id
    assert result["protected_values_returned"] is False


def test_controller_resume_already_claimed_does_not_claim_mutation(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    run_id = "run-11111111111111111111111111111111"
    session = FakeSession([
        FakeResponse(409, {
            "ok": False,
            "runId": run_id,
            "status": "RUNNING",
            "blocker": "RUN_ALREADY_CLAIMED",
        })
    ])
    client = ControllerRuntimeClient(session=session)

    result = client.resume_run(run_id)

    assert result["mutationPerformed"] is False
    assert result["observedEffect"] == "none"
    assert result["readbackVerified"] is False
    assert result["persistedRunId"] == run_id
    assert result["persistedEvidenceId"] is None


def test_controller_write_evidence_fails_closed_without_persisted_identity() -> None:
    result = ControllerRuntimeClient._controller_write_evidence(
        {"ok": True, "status": "COMPLETED"},
        expected_run_id="run-11111111111111111111111111111111",
    )

    assert result["mutationPerformed"] is False
    assert result["observedEffect"] == "none"
    assert result["readbackVerified"] is False
    assert result["operationId"] is None


def test_controller_external_event_rejects_secret_before_network(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    session = FakeSession([])
    client = ControllerRuntimeClient(session=session)

    with pytest.raises(ValueError, match="secret-shaped"):
        client.record_external_event(
            "run-11111111111111111111111111111111",
            source="github",
            external_identity="workflow:29648652001",
            event_type="workflow_completed",
            summary="Exact-head workflow completed.",
            payload={"token": "sk-proj-" + "x" * 30},
        )
    assert session.calls == []


def test_wolfram_cag_status_and_canary_are_secret_free(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    session = FakeSession([
        FakeResponse(200, {
            "ok": True,
            "status": "WOLFRAM_CAG_RUNTIME_STATUS",
            "secretValuesReturned": False,
        }),
        FakeResponse(200, {
            "ok": True,
            "status": "WOLFRAM_CAG_CANARIES_SUCCEEDED_UNVERIFIED",
            "secretValuesReturned": False,
        }),
    ])
    client = ProviderRuntimeClient(session=session)

    status = client.wolfram_cag_status()
    canary = client.wolfram_cag_canary(["wolfram.cag.compute", "wolfram.cag.results"])

    assert session.calls[0]["method"] == "GET"
    assert session.calls[0]["url"] == "http://backend:8787/api/internal/wolfram-cag/status"
    assert session.calls[1]["method"] == "POST"
    assert session.calls[1]["url"] == "http://backend:8787/api/internal/wolfram-cag/canary"
    assert session.calls[1]["json"] == {"components": ["wolfram.cag.compute", "wolfram.cag.results"]}
    assert status["protected_values_returned"] is False
    assert status["secret_argument_accepted"] is False
    assert canary["protected_values_returned"] is False
    assert canary["secret_argument_accepted"] is False


def test_wolfram_cag_canary_rejects_unknown_component_before_network(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    client = ProviderRuntimeClient(session=FakeSession([]))
    with pytest.raises(ValueError, match="unbekannte Wolfram-CAG-Komponente"):
        client.wolfram_cag_canary(["wolfram.cag.agent-one"])


def test_wolfram_source_intelligence_requires_explicit_egress_and_is_secret_free(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    session = FakeSession([
        FakeResponse(200, {
            "ok": True,
            "status": "WOLFRAM_SOURCE_INTELLIGENCE_SUCCEEDED_UNVERIFIED",
            "sourceExecuted": False,
            "sourceEgressOccurred": True,
            "mutationPerformed": False,
            "secretValuesReturned": False,
        })
    ])
    client = ProviderRuntimeClient(session=session)

    blocked = client.wolfram_source_intelligence(
        operation="parse",
        source="1+1",
        source_egress_approved=False,
    )
    assert blocked["blocker"] == "source_egress_approval_required"
    assert blocked["sourceEgressOccurred"] is False
    assert session.calls == []

    result = client.wolfram_source_intelligence(
        operation="parse",
        source="1+1",
        source_egress_approved=True,
    )
    assert session.calls[0]["method"] == "POST"
    assert session.calls[0]["url"] == "http://backend:8787/api/internal/wolfram-cag/source-intelligence"
    assert session.calls[0]["json"] == {
        "operation": "parse",
        "source": "1+1",
        "sourceEgressApproved": True,
    }
    assert result["protected_values_returned"] is False
    assert result["secret_argument_accepted"] is False
    assert result["sourceExecuted"] is False


def test_wolfram_source_intelligence_rejects_invalid_or_oversize_source_before_network(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    client = ProviderRuntimeClient(session=FakeSession([]))
    with pytest.raises(ValueError, match="operation"):
        client.wolfram_source_intelligence(
            operation="execute",
            source="1+1",
            source_egress_approved=True,
        )
    with pytest.raises(ValueError, match="32768"):
        client.wolfram_source_intelligence(
            operation="parse",
            source="x" * 32769,
            source_egress_approved=True,
        )


def test_openrouter_status_is_read_without_protected_values(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    session = FakeSession([
        FakeResponse(200, {
            "status": "ready",
            "routeId": "openrouter-paid-gpt-5-4-mini",
            "transport": "openrouter",
            "selectableModels": 7,
            "secretValuesReturned": False,
        })
    ])
    client = ProviderRuntimeClient(session=session)

    result = client.openrouter_status()

    call = session.calls[0]
    assert call["method"] == "GET"
    assert call["url"] == "http://backend:8787/api/internal/llm/openrouter/status"
    assert result["transport"] == "openrouter"
    assert result["routeId"] == "openrouter-paid-gpt-5-4-mini"
    assert result["protected_values_returned"] is False


def test_openrouter_free_status_activate_and_rotate_accept_no_secret(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    session = FakeSession([
        FakeResponse(200, {
            "ok": True,
            "status": "OPENROUTER_FREE_RUNTIME_STATUS",
            "secretValuesReturned": False,
        }),
        FakeResponse(200, {
            "ok": True,
            "status": "OPENROUTER_FREE_ROUTE_ACTIVATED",
            "providerModel": "openrouter/free",
            "secretValuesReturned": False,
        }),
        FakeResponse(200, {
            "ok": True,
            "status": "OPENROUTER_FREE_KEY_ROTATED",
            "providerModel": "openrouter/free",
            "secretValuesReturned": False,
        }),
    ])
    client = ProviderRuntimeClient(session=session)

    status = client.openrouter_free_status()
    activated = client.openrouter_free_activate()
    rotated = client.openrouter_free_key_rotate()

    assert session.calls[0]["url"] == (
        "http://backend:8787/api/internal/llm/openrouter/free/status"
    )
    assert session.calls[1]["url"] == (
        "http://backend:8787/api/internal/llm/openrouter/free/activate"
    )
    assert session.calls[1]["json"] == {}
    assert session.calls[2]["url"] == (
        "http://backend:8787/api/internal/llm/openrouter/management/rotate-free-key"
    )
    assert session.calls[2]["json"] == {}
    assert status["secret_argument_accepted"] is False
    assert activated["secret_argument_accepted"] is False
    assert rotated["secret_argument_accepted"] is False
    assert rotated["managementOperation"] == "rotate-free-execution-key"


def test_freellm_status_discover_and_reconcile_are_secret_free(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    source_id = "1a866402-68c4-4f40-8d09-55ed8deabf68"
    session = FakeSession([
        FakeResponse(200, {
            "ok": True,
            "providers": [{
                "sourceId": source_id,
                "keyFingerprintPresent": True,
                "readyCount": 0,
            }],
            "protectedValuesReturned": False,
        }),
        FakeResponse(200, {
            "ok": True,
            "sourceId": source_id,
            "ready": [{
                "modelId": "bootstrap-model",
                "routeId": "route-bootstrap",
                "receiptId": "freellm-route:route-bootstrap:receipt-a",
                "runtimeIdentity": {
                    "sourceRevisionVerified": True,
                    "imageDigestVerified": True,
                },
            }],
            "protectedValuesReturned": False,
        }),
        FakeResponse(200, {
            "ok": True,
            "sourceId": source_id,
            "ready": [{
                "modelId": "free-model",
                "routeId": "route-1",
                "receiptId": "freellm-route:route-1:receipt-b",
                "runtimeIdentity": {
                    "sourceRevisionVerified": True,
                    "imageDigestVerified": True,
                },
            }],
            "protectedValuesReturned": False,
        }),
    ])
    client = ProviderRuntimeClient(session=session)

    status = client.freellm_status()
    discovered = client.freellm_discover(source_id, max_models=100)
    reconciled = client.freellm_reconcile(source_id, max_models=100)

    status_call, discover_call, reconcile_call = session.calls
    assert status_call["method"] == "GET"
    assert status_call["url"] == "http://backend:8787/api/internal/llm/freellm/providers"
    assert discover_call["method"] == "POST"
    assert discover_call["url"] == (
        "http://backend:8787/api/internal/llm/freellm/providers/"
        f"{source_id}/discover"
    )
    assert discover_call["json"] == {"maxModels": 100}
    assert discover_call["timeout"] == 1200
    assert reconcile_call["method"] == "POST"
    assert reconcile_call["url"] == (
        "http://backend:8787/api/internal/llm/freellm/providers/"
        f"{source_id}/reconcile"
    )
    assert reconcile_call["json"] == {"maxModels": 100}
    assert reconcile_call["timeout"] == 1200
    assert status["protected_values_returned"] is False
    assert discovered["protected_values_returned"] is False
    assert discovered["secret_argument_accepted"] is False
    assert discovered["mutationPerformed"] is True
    assert discovered["observedEffect"] == "provider-route-receipts-written"
    assert discovered["readbackVerified"] is True
    assert discovered["writtenReceiptIds"] == ["freellm-route:route-bootstrap:receipt-a"]
    assert reconciled["protected_values_returned"] is False
    assert reconciled["secret_argument_accepted"] is False
    assert reconciled["mutationPerformed"] is True
    assert reconciled["observedEffect"] == "provider-route-receipts-written"
    assert reconciled["readbackVerified"] is True
    assert reconciled["writtenReceiptIds"] == ["freellm-route:route-1:receipt-b"]


def test_freellm_discover_and_reconcile_reject_invalid_source_before_network(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    session = FakeSession([])
    client = ProviderRuntimeClient(session=session)

    with pytest.raises(ValueError, match="source_id ist ungültig"):
        client.freellm_discover("../../owner-secret")
    with pytest.raises(ValueError, match="source_id ist ungültig"):
        client.freellm_reconcile("../../owner-secret")
    assert session.calls == []


def test_openrouter_activation_accepts_only_route_identity(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://backend:8787")
    route_id = "openrouter-paid-gpt-5-4-mini"
    session = FakeSession([
        FakeResponse(200, {
            "ok": True,
            "status": "ready",
            "routeId": route_id,
            "transport": "openrouter",
        }),
    ])
    client = ProviderRuntimeClient(session=session)

    result = client.activate(route_id)

    activation_call = session.calls[0]
    assert activation_call["method"] == "POST"
    assert activation_call["url"] == "http://backend:8787/api/internal/llm/openrouter/activate"
    assert activation_call["json"] == {"routeId": route_id}
    assert activation_call["timeout"] == 1200
    assert result["transport"] == "openrouter"
    assert result["protected_values_returned"] is False


def test_litellm_provider_route_activation_alias_is_retired_without_network(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    session = FakeSession([])
    client = OwnerInputClient(session=session)

    result = client.activate_litellm_provider_route("../../etc/passwd")

    assert result["status"] == "RETIRED"
    assert result["blocker"] == "legacy_litellm_runtime_retired"
    assert result["replacement"] == "openrouter_provider_activate"
    assert result["secret_argument_accepted"] is False
    assert session.calls == []


def test_provider_activation_rejects_path_escape_before_network(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    session = FakeSession([])
    client = ProviderRuntimeClient(session=session)

    with pytest.raises(ValueError, match="route_id ist ungültig"):
        client.activate("../../owner-secret")
    assert session.calls == []


def test_status_rejects_non_uuid_before_network(monkeypatch) -> None:
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "bridge-key")
    session = FakeSession([])
    client = OwnerInputClient(session=session)

    with pytest.raises(ValueError, match="ungültig"):
        client.status("../../etc/passwd")
    assert session.calls == []
