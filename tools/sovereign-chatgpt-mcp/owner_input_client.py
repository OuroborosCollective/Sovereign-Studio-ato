"""Metadata-only client for owner-controlled protected input requests.

Protected values never pass through the MCP tool arguments or responses. The
owner enters them only in the authenticated backend owner surface.
"""

from __future__ import annotations

import json
import os
import re
import urllib.parse
import uuid
from typing import Any

import requests

REQUEST_ID_RE = re.compile(r"^[0-9a-fA-F-]{36}$")
ROUTE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{2,159}$")
WOLFRAM_CAG_COMPONENT_IDS = frozenset({
    "wolfram.cag.hints",
    "wolfram.cag.compute",
    "wolfram.cag.results",
    "wolfram.cag.context",
})
WOLFRAM_SOURCE_OPERATIONS = frozenset({"parse", "inspect", "format_preview"})
MAX_WOLFRAM_SOURCE_BYTES = 32 * 1024
RUN_ID_RE = re.compile(r"^run-[0-9a-f]{32}$")
EVIDENCE_ID_RE = re.compile(r"^evidence-[0-9a-f]{32}$")
EXTERNAL_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{2,159}$")
EXTERNAL_EVENT_SOURCES = frozenset({"mcp", "broker", "github", "browserless", "tika", "gotenberg", "database"})
FREELLM_KEYLESS_PROVIDER_IDS = frozenset({"kilo", "ovh"})
MAX_TEXT = 1000
MAX_OPERATOR_MISSION = 20_000
MAX_OPERATOR_EVIDENCE = 250_000
OPERATOR_SECRET_MARKERS = (
    "sk-proj-",
    "github_pat_",
    "ghp_",
    "authorization: bearer",
    "begin openssh private key",
    "begin rsa private key",
)
ALLOWED_TARGETS = {
    "github_token": "GitHub Zugriffsschlüssel / PAT",
    "openai_api_key": "OpenAI API-Key",
    "neuro_openai_api_key": "Neuro OpenAI API-Key",
    "openrouter_api_key": "OpenRouter API-Key für bezahlte Modelle",
    "openrouter_free_api_key": "OpenRouter API-Key nur für kostenlose Modelle",
    "openrouter_management_api_key": "OpenRouter Management API Key",
    "agent_zero_api_key": "Agent Zero API-Key",
    "notion_integration_token": "Notion Integration Token",
    "wolfram_cag_api_key": "Wolfram CAG API-Key",
    "n8n_sovereign_api_key": "n8n Public API-Key für Sovereign Studio",
    "n8n_aurion_api_key": "n8n Public API-Key für Echoes of Aurion",
    "hf_publication_rights": "HF-Publikationsrechte JSON-Receipt",
    "hf_cag_staging_publish_request": "Zum Publizieren exakt PUBLISH eingeben",
    "proven_learning_confirmation": "Exakter Learning-Plan-Hash",
}


class OwnerInputClient:
    def __init__(self, session: requests.Session | None = None) -> None:
        self.base_url = os.getenv(
            "SOVEREIGN_BACKEND_INTERNAL_URL",
            "http://sovereign-backend:8787",
        ).strip().rstrip("/")
        self.request_key = os.getenv("SOVEREIGN_OWNER_REQUEST_KEY", "").strip()
        public_url = os.getenv(
            "SOVEREIGN_BACKEND_PUBLIC_URL",
            "https://sovereign-backend.arelorian.de",
        ).strip().rstrip("/")
        parsed_public_url = urllib.parse.urlsplit(public_url)
        if (
            parsed_public_url.scheme != "https"
            or not parsed_public_url.hostname
            or parsed_public_url.username
            or parsed_public_url.password
            or parsed_public_url.query
            or parsed_public_url.fragment
        ):
            raise RuntimeError("SOVEREIGN_BACKEND_PUBLIC_URL muss eine sichere HTTPS-Origin sein")
        self.public_base_url = public_url
        self.session = session or requests.Session()

    def _owner_url(self, request_id: str) -> str:
        selected = str(request_id or "").strip()
        if not REQUEST_ID_RE.fullmatch(selected):
            raise RuntimeError("Owner-Freigabe-Anfrage lieferte keine gültige Request-ID")
        try:
            normalized = str(uuid.UUID(selected))
        except ValueError as exc:
            raise RuntimeError("Owner-Freigabe-Anfrage lieferte keine gültige Request-ID") from exc
        return (
            f"{self.public_base_url}/owner-approvals"
            f"?request_id={urllib.parse.quote(normalized, safe='')}"
        )

    def _headers(self) -> dict[str, str]:
        if not self.request_key:
            raise RuntimeError("SOVEREIGN_OWNER_REQUEST_KEY ist nicht konfiguriert")
        return {
            "X-Sovereign-Owner-Request-Key": self.request_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def _request(
        self,
        method: str,
        path: str,
        *,
        json_body: dict[str, Any] | None = None,
        expected: tuple[int, ...] = (200,),
        timeout: int = 15,
    ) -> dict[str, Any]:
        try:
            response = self.session.request(
                method,
                f"{self.base_url}{path}",
                headers=self._headers(),
                json=json_body,
                timeout=max(1, min(int(timeout), 1200)),
            )
        except requests.RequestException as exc:
            raise RuntimeError(f"Owner-Freigabe-Backend ist nicht erreichbar: {exc}") from exc
        if response.status_code not in expected:
            try:
                error_payload = response.json()
            except ValueError:
                error_payload = {}
            detail = str(error_payload.get("blocker") or error_payload.get("error") or error_payload.get("reason") or "")[:240]
            suffix = f": {detail}" if detail else ""
            raise RuntimeError(f"Owner-Freigabe-Backend meldet HTTP {response.status_code}{suffix}")
        payload = response.json()
        if not isinstance(payload, dict):
            raise RuntimeError("Owner-Freigabe-Backend lieferte keine gültige Antwort")
        return payload

    def neuro_advice(self, body: dict[str, Any]) -> dict[str, Any]:
        """Send only review data to the protected backend without redirects or retries."""
        if self.base_url != "http://sovereign-backend:8787":
            raise RuntimeError("Neuro backend origin is not the internal service")
        try:
            with requests.Session() as session:
                session.trust_env = False
                response = session.post(
                    self.base_url + "/api/internal/neuro/advice",
                    headers=self._headers(), json=body, timeout=(3, 20), allow_redirects=False,
                )
                if response.status_code != 200:
                    raise RuntimeError("Neuro backend response unavailable")
                payload = response.json()
        except (requests.RequestException, ValueError):
            raise RuntimeError("Neuro backend response unavailable") from None
        if not isinstance(payload, dict):
            raise RuntimeError("Neuro backend response invalid")
        return payload

    def create_request(
        self,
        *,
        target_id: str,
        title: str,
        reason: str,
        field_label: str = "",
        expires_in_seconds: int = 900,
    ) -> dict[str, Any]:
        selected_target = str(target_id or "").strip()
        if selected_target not in ALLOWED_TARGETS:
            raise ValueError("Owner-Ziel ist nicht allowlistet")
        clean_title = str(title or "").strip()[:160]
        clean_reason = str(reason or "").strip()[:MAX_TEXT]
        clean_label = str(field_label or ALLOWED_TARGETS[selected_target]).strip()[:120]
        if not clean_title or not clean_reason or not clean_label:
            raise ValueError("Titel, Begründung und Feldbezeichnung sind erforderlich")
        ttl = max(60, min(int(expires_in_seconds), 3600))
        payload = self._request(
            "POST",
            "/api/internal/owner-input/requests",
            json_body={
                "targetId": selected_target,
                "title": clean_title,
                "reason": clean_reason,
                "fieldLabel": clean_label,
                "expiresInSeconds": ttl,
            },
            expected=(201,),
        )
        request_payload = payload.get("request")
        if not isinstance(request_payload, dict) or not request_payload.get("id"):
            raise RuntimeError("Owner-Freigabe-Anfrage wurde nicht bestätigt")
        owner_url = self._owner_url(str(request_payload["id"]))
        return {
            "ok": True,
            "status": "OWNER_INPUT_REQUESTED",
            "request": request_payload,
            "owner_url": owner_url,
            "protected_value_transport": "owner_ui_only",
            "llm_can_receive_protected_value": False,
        }

    def status(self, request_id: str) -> dict[str, Any]:
        selected = str(request_id or "").strip()
        if not REQUEST_ID_RE.fullmatch(selected):
            raise ValueError("request_id ist ungültig")
        try:
            uuid.UUID(selected)
        except ValueError as exc:
            raise ValueError("request_id ist ungültig") from exc
        payload = self._request(
            "GET",
            f"/api/internal/owner-input/requests/{selected}",
        )
        request_payload = payload.get("request")
        if not isinstance(request_payload, dict):
            raise RuntimeError("Owner-Freigabe-Status ist unvollständig")
        return {
            "ok": True,
            "status": "OWNER_INPUT_STATUS",
            "request": request_payload,
            "owner_url": self._owner_url(selected),
            "protected_value_returned": False,
        }

    def activate_provider_route(
        self,
        *,
        route_id: str,
        owner_request_id: str,
    ) -> dict[str, Any]:
        del route_id, owner_request_id
        return {
            "ok": False,
            "status": "RETIRED",
            "blocker": "legacy_litellm_runtime_retired",
            "replacement": "ProviderRuntimeClient.openrouter_activate",
            "protected_values_returned": False,
            "activation_transport": "none",
        }

    def activate_litellm_provider_route(self, route_id: str) -> dict[str, Any]:
        del route_id
        return {
            "ok": False,
            "status": "RETIRED",
            "blocker": "legacy_litellm_runtime_retired",
            "replacement": "openrouter_provider_activate",
            "protected_values_returned": False,
            "secret_argument_accepted": False,
        }

    def plan_proven_learning(self, record: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(record, dict):
            raise ValueError("record muss ein Objekt sein")
        return self._request(
            "POST",
            "/api/internal/proven-learning/plan",
            json_body={"record": record},
        )

    def apply_proven_learning(
        self,
        *,
        request_id: str = "",
        confirmation_sha256: str,
        record: dict[str, Any],
    ) -> dict[str, Any]:
        selected_request = str(request_id or "").strip()
        selected_hash = str(confirmation_sha256 or "").strip().lower()
        if selected_request:
            if not REQUEST_ID_RE.fullmatch(selected_request):
                raise ValueError("request_id ist ungültig")
            try:
                uuid.UUID(selected_request)
            except ValueError as exc:
                raise ValueError("request_id ist ungültig") from exc
        if not re.fullmatch(r"[0-9a-f]{64}", selected_hash):
            raise ValueError("confirmation_sha256 ist ungültig")
        if not isinstance(record, dict):
            raise ValueError("record muss ein Objekt sein")
        return self._request(
            "POST",
            "/api/internal/proven-learning/apply",
            json_body={
                "requestId": selected_request,
                "confirmationSha256": selected_hash,
                "record": record,
            },
            expected=(200,),
            timeout=120,
        )


class ProviderRuntimeClient(OwnerInputClient):
    """Secret-free operator client for paid routes and managed direct FreeLLM."""

    @staticmethod
    def _source_id(source_id: str) -> str:
        selected = str(source_id or "").strip()
        try:
            return str(uuid.UUID(selected))
        except (ValueError, AttributeError, TypeError) as exc:
            raise ValueError("source_id ist ungültig") from exc

    @staticmethod
    def _route_id(route_id: str) -> str:
        selected = str(route_id or "").strip()
        if not ROUTE_ID_RE.fullmatch(selected):
            raise ValueError("route_id ist ungültig")
        return selected

    def wolfram_cag_status(self) -> dict[str, Any]:
        payload = self._request(
            "GET",
            "/api/internal/wolfram-cag/status",
            timeout=30,
        )
        return {
            **payload,
            "protected_values_returned": False,
            "secret_argument_accepted": False,
        }

    def wolfram_cag_canary(self, components: list[str] | None = None) -> dict[str, Any]:
        selected = list(components or [])
        if len(selected) > len(WOLFRAM_CAG_COMPONENT_IDS):
            raise ValueError("zu viele Wolfram-CAG-Komponenten")
        if any(component not in WOLFRAM_CAG_COMPONENT_IDS for component in selected):
            raise ValueError("unbekannte Wolfram-CAG-Komponente")
        payload = self._request(
            "POST",
            "/api/internal/wolfram-cag/canary",
            json_body={"components": selected},
            expected=(200, 400, 401, 409, 500, 502, 503),
            timeout=300,
        )
        return {
            **payload,
            "protected_values_returned": False,
            "secret_argument_accepted": False,
        }

    def wolfram_source_intelligence(
        self,
        *,
        operation: str,
        source: str,
        source_egress_approved: bool = False,
    ) -> dict[str, Any]:
        selected_operation = str(operation or "").strip()
        if selected_operation not in WOLFRAM_SOURCE_OPERATIONS:
            raise ValueError("operation ist ungültig")
        if not isinstance(source, str) or not source:
            raise ValueError("source muss ein nicht-leerer String sein")
        if "\x00" in source:
            raise ValueError("source enthält ein unzulässiges NUL-Byte")
        source_bytes = source.encode("utf-8")
        if len(source_bytes) > MAX_WOLFRAM_SOURCE_BYTES:
            raise ValueError("source überschreitet das 32768-Byte-Limit")
        if source_egress_approved is not True:
            return {
                "ok": False,
                "status": "WOLFRAM_SOURCE_INTELLIGENCE_BLOCKED",
                "blocker": "source_egress_approval_required",
                "sourceEgressOccurred": False,
                "mutationPerformed": False,
                "protected_values_returned": False,
                "secret_argument_accepted": False,
            }
        payload = self._request(
            "POST",
            "/api/internal/wolfram-cag/source-intelligence",
            json_body={
                "operation": selected_operation,
                "source": source,
                "sourceEgressApproved": True,
            },
            expected=(200, 400, 401, 403, 409, 500, 502, 503),
            timeout=180,
        )
        return {
            **payload,
            "protected_values_returned": False,
            "secret_argument_accepted": False,
        }

    def wolfram_cag_bind_runtime_evidence(
        self,
        *,
        expected_revision: str,
        expected_image_digest: str,
        bindings: list[dict[str, Any]],
    ) -> dict[str, Any]:
        revision = str(expected_revision or "").strip().casefold()
        digest = str(expected_image_digest or "").strip().casefold()
        if not re.fullmatch(r"[0-9a-f]{40}", revision):
            raise ValueError("expected_revision ist ungültig")
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
            raise ValueError("expected_image_digest ist ungültig")
        if not isinstance(bindings, list) or not bindings or len(bindings) > 4:
            raise ValueError("bindings muss ein Array mit 1 bis 4 Einträgen sein")
        rendered = json.dumps(bindings, ensure_ascii=False, sort_keys=True)
        if len(rendered.encode("utf-8")) > 100_000:
            raise ValueError("bindings überschreitet das Operator-Limit")
        if any(marker in rendered.casefold() for marker in OPERATOR_SECRET_MARKERS):
            raise ValueError("Secret-förmige Runtime-Evidence ist verboten")
        payload = self._request(
            "POST",
            "/api/internal/wolfram-cag/runtime-evidence-bind",
            json_body={
                "expectedRevision": revision,
                "expectedImageDigest": digest,
                "bindings": bindings,
            },
            expected=(200, 400, 401, 409, 500),
            timeout=120,
        )
        return {
            **payload,
            "protected_values_returned": False,
            "secret_argument_accepted": False,
        }

    def openrouter_status(self) -> dict[str, Any]:
        payload = self._request(
            "GET",
            "/api/internal/llm/openrouter/status",
            timeout=30,
        )
        return {
            **payload,
            "routeId": str(payload.get("routeId") or "openrouter-paid-gpt-5-4-mini"),
            "transport": "openrouter",
            "protected_values_returned": False,
        }

    def openrouter_activate(self, route_id: str = "openrouter-paid-gpt-5-4-mini") -> dict[str, Any]:
        selected = self._route_id(route_id)
        payload = self._request(
            "POST",
            "/api/internal/llm/openrouter/activate",
            json_body={"routeId": selected},
            expected=(200, 404, 409, 429, 500, 502, 503),
            timeout=1200,
        )
        return {
            **payload,
            "routeId": str(payload.get("routeId") or selected),
            "transport": "openrouter",
            "protected_values_returned": False,
            "secret_argument_accepted": False,
        }

    def openrouter_free_status(self) -> dict[str, Any]:
        payload = self._request(
            "GET",
            "/api/internal/llm/openrouter/free/status",
            timeout=30,
        )
        return {
            **payload,
            "transport": "openrouter",
            "providerModel": "openrouter/free",
            "protected_values_returned": False,
            "secret_argument_accepted": False,
        }

    def openrouter_free_activate(self) -> dict[str, Any]:
        payload = self._request(
            "POST",
            "/api/internal/llm/openrouter/free/activate",
            json_body={},
            expected=(200, 400, 401, 402, 403, 409, 429, 500, 502, 503),
            timeout=1200,
        )
        return {
            **payload,
            "transport": "openrouter",
            "providerModel": "openrouter/free",
            "protected_values_returned": False,
            "secret_argument_accepted": False,
        }

    def openrouter_free_key_rotate(self) -> dict[str, Any]:
        payload = self._request(
            "POST",
            "/api/internal/llm/openrouter/management/rotate-free-key",
            json_body={},
            expected=(200, 207, 400, 401, 402, 403, 409, 429, 500, 502, 503),
            timeout=1200,
        )
        return {
            **payload,
            "transport": "openrouter",
            "providerModel": "openrouter/free",
            "managementOperation": "rotate-free-execution-key",
            "protected_values_returned": False,
            "secret_argument_accepted": False,
        }

    def list_deployments(self) -> dict[str, Any]:
        return {
            "ok": False,
            "status": "RETIRED",
            "blocker": "legacy_litellm_runtime_retired",
            "replacement": "openrouter_status",
            "deployments": [],
            "protected_values_returned": False,
        }

    def freellm_status(self) -> dict[str, Any]:
        payload = self._request(
            "GET",
            "/api/internal/llm/freellm/providers",
            timeout=30,
        )
        providers = payload.get("providers")
        return {
            **payload,
            "providers": providers if isinstance(providers, list) else [],
            "protected_values_returned": False,
        }

    @staticmethod
    def _keyless_provider_id(provider_id: str) -> str:
        selected = str(provider_id or "").strip().lower()
        if selected not in FREELLM_KEYLESS_PROVIDER_IDS:
            raise ValueError("provider_id ist nicht als aktueller keyless Provider allowlistet")
        return selected

    def freellm_keyless_activate(self, provider_id: str) -> dict[str, Any]:
        selected = self._keyless_provider_id(provider_id)
        payload = self._request(
            "POST",
            (
                "/api/internal/llm/freellm/provider-credentials/"
                f"{urllib.parse.quote(selected, safe='')}/keyless"
            ),
            json_body={"enabled": True},
            expected=(200, 409, 500),
            timeout=30,
        )
        return {
            **payload,
            "providerId": str(payload.get("providerId") or selected),
            "protected_values_returned": False,
            "secret_argument_accepted": False,
            "route_ready_claimed": False,
        }

    @staticmethod
    def _bounded_model_count(max_models: int) -> int:
        if isinstance(max_models, bool) or not isinstance(max_models, int):
            raise ValueError("max_models muss eine ganze Zahl sein")
        return max(1, min(max_models, 100))

    @staticmethod
    def _freellm_write_evidence(payload: dict[str, Any]) -> dict[str, Any]:
        ready = payload.get("ready")
        ready_items = ready if isinstance(ready, list) else []
        receipt_ids = sorted({
            str(item.get("receiptId") or "").strip()
            for item in ready_items
            if isinstance(item, dict) and str(item.get("receiptId") or "").strip()
        })
        mutation_performed = bool(receipt_ids)
        return {
            "mutationPerformed": mutation_performed,
            "observedEffect": "provider-route-receipts-written" if mutation_performed else "none",
            "readbackVerified": bool(
                mutation_performed
                and all(
                    isinstance(item.get("runtimeIdentity"), dict)
                    and item["runtimeIdentity"].get("sourceRevisionVerified") is True
                    and item["runtimeIdentity"].get("imageDigestVerified") is True
                    for item in ready_items
                    if isinstance(item, dict) and str(item.get("receiptId") or "").strip()
                )
            ),
            "writtenReceiptIds": receipt_ids,
        }

    def freellm_discover(self, source_id: str, max_models: int = 20) -> dict[str, Any]:
        selected = self._source_id(source_id)
        bounded_max = self._bounded_model_count(max_models)
        payload = self._request(
            "POST",
            f"/api/internal/llm/freellm/providers/{selected}/discover",
            json_body={"maxModels": bounded_max},
            expected=(200, 409, 502, 503),
            timeout=1200,
        )
        return {
            **payload,
            **self._freellm_write_evidence(payload),
            "sourceId": str(payload.get("sourceId") or selected),
            "protected_values_returned": False,
            "secret_argument_accepted": False,
        }

    def freellm_reconcile(self, source_id: str, max_models: int = 20) -> dict[str, Any]:
        selected = self._source_id(source_id)
        bounded_max = self._bounded_model_count(max_models)
        payload = self._request(
            "POST",
            f"/api/internal/llm/freellm/providers/{selected}/reconcile",
            json_body={"maxModels": bounded_max},
            expected=(200, 409, 503),
            timeout=1200,
        )
        return {
            **payload,
            **self._freellm_write_evidence(payload),
            "sourceId": str(payload.get("sourceId") or selected),
            "protected_values_returned": False,
            "secret_argument_accepted": False,
        }

    def activate(self, route_id: str) -> dict[str, Any]:
        return self.openrouter_activate(route_id)


class ControllerRuntimeClient(OwnerInputClient):
    @staticmethod
    def _controller_write_evidence(
        payload: dict[str, Any],
        *,
        expected_run_id: str = "",
        require_event: bool = False,
        require_resume_claim: bool = False,
    ) -> dict[str, Any]:
        run = payload.get("run") if isinstance(payload.get("run"), dict) else {}
        event = payload.get("event") if isinstance(payload.get("event"), dict) else {}
        observed_run_id = str(
            payload.get("runId")
            or payload.get("run_id")
            or run.get("run_id")
            or ""
        ).strip()
        observed_run_verified = bool(
            RUN_ID_RE.fullmatch(observed_run_id)
            and (not expected_run_id or observed_run_id == expected_run_id)
        )
        scoped_run_id = observed_run_id or str(expected_run_id or "").strip()
        scoped_run_verified = bool(RUN_ID_RE.fullmatch(scoped_run_id))
        event_id = str(event.get("eventId") or event.get("event_id") or "").strip()
        event_verified = bool(event_id and event.get("created") is not False)
        resume_claim_evidence_id = str(payload.get("resumeClaimEvidenceId") or "").strip()
        resume_claim_verified = bool(
            EVIDENCE_ID_RE.fullmatch(resume_claim_evidence_id)
            and payload.get("resumed") is True
        )
        if require_event:
            write_verified = bool(event_verified and scoped_run_verified)
        elif require_resume_claim:
            write_verified = bool(observed_run_verified and resume_claim_verified)
        else:
            write_verified = observed_run_verified
        return {
            "operationId": event_id or resume_claim_evidence_id or observed_run_id or None,
            "mutationPerformed": write_verified,
            "observedEffect": (
                "controller-event-persisted"
                if require_event and write_verified
                else (
                    "controller-resume-claim-persisted"
                    if require_resume_claim and write_verified
                    else ("controller-run-persisted" if write_verified else "none")
                )
            ),
            "readbackVerified": write_verified,
            "persistedRunId": scoped_run_id or None,
            "persistedEventId": event_id or None,
            "persistedEvidenceId": resume_claim_evidence_id or None,
        }

    def _run_id(self, run_id: str) -> str:
        selected = str(run_id or "").strip()
        if not RUN_ID_RE.fullmatch(selected):
            raise ValueError("run_id ist ungültig")
        return selected

    def start_run(
        self,
        mission: str,
        evidence: str = "",
        mode: str = "paid",
        intent_mode: str = "auto",
    ) -> dict[str, Any]:
        bounded_mission = str(mission or "").strip()
        bounded_evidence = str(evidence or "").strip()
        selected_mode = str(mode or "paid").strip().lower()
        selected_intent_mode = str(intent_mode or "auto").strip().casefold().replace("-", "_").replace(" ", "_")
        if not bounded_mission:
            raise ValueError("mission ist erforderlich")
        if len(bounded_mission) > MAX_OPERATOR_MISSION:
            raise ValueError("mission überschreitet das Operator-Limit")
        if len(bounded_evidence) > MAX_OPERATOR_EVIDENCE:
            raise ValueError("evidence überschreitet das Operator-Limit")
        normalized = f"{bounded_mission}\n{bounded_evidence}".casefold()
        if any(marker in normalized for marker in OPERATOR_SECRET_MARKERS):
            raise ValueError("Secret-förmiger Inhalt ist im Operator-Start verboten")
        if selected_mode not in {"paid", "free"}:
            raise ValueError("mode muss paid oder free sein")
        if selected_intent_mode not in {"auto", "conversation", "read_only_analysis", "repository_execution"}:
            raise ValueError("intent_mode ist ungültig")
        payload = self._request(
            "POST",
            "/api/internal/controller/runs",
            json_body={
                "mission": bounded_mission,
                "evidence": bounded_evidence,
                "mode": selected_mode,
                "intentMode": selected_intent_mode,
            },
            expected=(200, 202, 502, 503),
            timeout=1200,
        )
        return {
            **payload,
            **self._controller_write_evidence(payload),
            "protected_values_returned": False,
        }

    def list_runs(self, limit: int = 20) -> dict[str, Any]:
        bounded_limit = max(1, min(int(limit), 100))
        payload = self._request(
            "GET",
            f"/api/internal/controller/runs?limit={bounded_limit}",
            timeout=30,
        )
        return {
            **payload,
            "status": "CONTROLLER_RUNS",
            "protected_values_returned": False,
        }

    def run_status(self, run_id: str) -> dict[str, Any]:
        selected = self._run_id(run_id)
        payload = self._request(
            "GET",
            f"/api/internal/controller/runs/{selected}",
            timeout=30,
        )
        return {
            **payload,
            "status": "CONTROLLER_RUN_STATUS",
            "protected_values_returned": False,
        }

    @staticmethod
    def _fleet_preview_payload(payload: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(payload, dict):
            raise ValueError("fleet payload must be an object")
        rendered = json.dumps(payload, ensure_ascii=False, sort_keys=True)
        if len(rendered.encode("utf-8")) > 120_000:
            raise ValueError("fleet payload exceeds the bounded input limit")
        if any(marker in rendered.casefold() for marker in OPERATOR_SECRET_MARKERS):
            raise ValueError("secret-shaped material is forbidden in fleet input")
        return payload

    def fleet_plan_preview(self, payload: dict[str, Any]) -> dict[str, Any]:
        response = self._request(
            "POST",
            "/api/internal/controller/fleet/plan-preview",
            json_body=self._fleet_preview_payload(payload),
            timeout=30,
        )
        return {
            **response,
            "status": "FLEET_PLAN_PREVIEW",
            "readOnly": True,
            "mutationPerformed": False,
            "protected_values_returned": False,
        }

    def fleet_projection_preview(self, payload: dict[str, Any]) -> dict[str, Any]:
        response = self._request(
            "POST",
            "/api/internal/controller/fleet/projection-preview",
            json_body=self._fleet_preview_payload(payload),
            timeout=30,
        )
        return {
            **response,
            "status": "FLEET_PROJECTION_PREVIEW",
            "readOnly": True,
            "mutationPerformed": False,
            "protected_values_returned": False,
        }

    def fleet_verdict_preview(self, payload: dict[str, Any]) -> dict[str, Any]:
        response = self._request(
            "POST",
            "/api/internal/controller/fleet/verdict-preview",
            json_body=self._fleet_preview_payload(payload),
            timeout=30,
        )
        return {
            **response,
            "status": "FLEET_VERDICT_PREVIEW",
            "readOnly": True,
            "mutationPerformed": False,
            "protected_values_returned": False,
        }

    def record_external_event(
        self,
        run_id: str,
        *,
        source: str,
        external_identity: str,
        event_type: str,
        summary: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        selected = self._run_id(run_id)
        normalized_source = str(source or "").strip().lower()
        normalized_identity = str(external_identity or "").strip()
        normalized_type = str(event_type or "").strip()[:120]
        normalized_summary = str(summary or "").strip()[:2000]
        if normalized_source not in EXTERNAL_EVENT_SOURCES:
            raise ValueError("source is not allowlisted for external events")
        if not EXTERNAL_ID_RE.fullmatch(normalized_identity):
            raise ValueError("external_identity is invalid")
        if not normalized_type or not normalized_summary:
            raise ValueError("event_type and summary are required")
        if not isinstance(payload, dict):
            raise ValueError("payload must be an object")
        body = {
            "source": normalized_source,
            "externalIdentity": normalized_identity,
            "eventType": normalized_type,
            "summary": normalized_summary,
            "payload": payload,
        }
        rendered = json.dumps(body, ensure_ascii=False, sort_keys=True)
        if len(rendered.encode("utf-8")) > 120_000:
            raise ValueError("external event exceeds the bounded input limit")
        if any(marker in rendered.casefold() for marker in OPERATOR_SECRET_MARKERS):
            raise ValueError("secret-shaped material is forbidden in external events")
        response = self._request(
            "POST",
            f"/api/internal/controller/runs/{selected}/events/external",
            json_body=body,
            expected=(200, 201),
            timeout=30,
        )
        return {
            **response,
            **self._controller_write_evidence(
                response,
                expected_run_id=selected,
                require_event=True,
            ),
            "status": "CONTROLLER_EXTERNAL_EVENT_RECORDED",
            "protected_values_returned": False,
        }

    def resume_run(self, run_id: str, evidence: str = "") -> dict[str, Any]:
        selected = self._run_id(run_id)
        bounded_evidence = str(evidence or "").strip()
        if len(bounded_evidence) > MAX_OPERATOR_EVIDENCE:
            raise ValueError("evidence überschreitet das Operator-Limit")
        normalized = bounded_evidence.casefold()
        if any(marker in normalized for marker in OPERATOR_SECRET_MARKERS):
            raise ValueError("Secret-förmige Evidence ist im Operator-Resume verboten")
        payload = self._request(
            "POST",
            f"/api/internal/controller/runs/{selected}/resume",
            json_body={"evidence": bounded_evidence},
            expected=(200, 202, 409, 502, 503),
            timeout=1200,
        )
        return {
            **payload,
            **self._controller_write_evidence(
                payload,
                expected_run_id=selected,
                require_resume_claim=True,
            ),
            "protected_values_returned": False,
        }
