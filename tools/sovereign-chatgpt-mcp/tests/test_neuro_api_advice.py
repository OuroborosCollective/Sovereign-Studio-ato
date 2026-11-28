"""MCP adapter checks with a double at the external backend HTTP boundary."""

import asyncio

import pytest
import requests

from neuro_api_advice import advise
from owner_input_client import OwnerInputClient


REVISION = "a" * 40
SCOPE = {"source_revision": REVISION, "disciplines": ["architecture"], "context": "Review the ownership boundary."}
ADVICE = {"findings": ["Review evidence."], "suggested_checks": [], "uncertainties": []}


@pytest.fixture
def backend(monkeypatch):
    calls = []
    state = {
        "status_code": 200,
        "response": {"failure": None, "attempted": True, "advice": ADVICE},
    }
    monkeypatch.setenv("SOVEREIGN_OWNER_REQUEST_KEY", "service-fixture-only")
    monkeypatch.setenv("SOVEREIGN_BACKEND_INTERNAL_URL", "http://sovereign-backend:8787")

    def post(session, url, **kwargs):
        calls.append((session.trust_env, url, kwargs))
        if state.get("timeout"):
            raise requests.Timeout("private upstream metadata")
        response = requests.Response()
        response.status_code = state["status_code"]
        import json
        response._content = json.dumps(state["response"]).encode()
        return response

    monkeypatch.setattr(requests.Session, "post", post)
    return calls, state


def run(**updates):
    return asyncio.run(advise(**(SCOPE | updates), owner_input=OwnerInputClient()))


def test_valid_advice_has_a_billable_external_effect_and_unverified_billing(backend):
    calls, _ = backend
    result = run()
    assert result["data"]["advice"] == ADVICE
    assert result["data"]["adviceIsUntrusted"]
    assert result["data"]["route"] == "neuro_openai_api"
    assert result["observedEffect"] == "external-write"
    assert result["evidence"]["modelRequestAttempted"] is True
    assert result["evidence"]["billingReadbackVerified"] is False
    [(trust_env, url, request)] = calls
    assert trust_env is False
    assert url == "http://sovereign-backend:8787/api/internal/neuro/advice"
    assert request["allow_redirects"] is False
    assert request["json"] == SCOPE


@pytest.mark.parametrize(("changes", "failure"), [
    ({"source_revision": "unknown"}, "INVALID_REVIEW_SCOPE"),
    ({"context": "Authorization: Bearer fixture-private-value"}, "UNSAFE_CONTEXT"),
    ({"context": "€" * 2001}, "INVALID_REVIEW_SCOPE"),
])
def test_invalid_input_does_not_reach_the_backend(backend, changes, failure):
    calls, _ = backend
    result = run(**changes)
    assert result["failureFamily"] == failure
    assert result["observedEffect"] == "none"
    assert calls == []


def test_disabled_backend_projects_chatgpt_fallback(backend):
    _, state = backend
    state["response"] = {"failure": "PROVIDER_BILLING_DISABLED", "attempted": False, "advice": None}
    result = run()
    assert result["failureFamily"] == "PROVIDER_BILLING_DISABLED"
    assert result["data"]["route"] == "chatgpt_mcp"
    assert result["evidence"]["modelRequestAttempted"] is False


@pytest.mark.parametrize("change", [
    {"timeout": True},
    {"status_code": 307},
    {"response": {"failure": None, "attempted": True, "advice": ADVICE, "unexpected": "private backend metadata"}},
])
def test_unknown_bridge_outcome_is_not_retried_or_reported_as_unattempted(backend, change):
    calls, state = backend
    state.update(change)
    result = run()
    assert result["failureFamily"] == "NEURO_BACKEND_OUTCOME_UNKNOWN"
    assert result["data"]["route"] == "chatgpt_mcp"
    assert result["evidence"]["modelRequestAttempted"] is None
    assert "private" not in repr(result)
    assert len(calls) == 1
