"""MCP projection of optional, project-billed Neuro advisory inference."""

from __future__ import annotations

import asyncio
import re
from typing import Annotated, Literal

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from owner_input_client import OwnerInputClient
from policy import contains_secret_shaped_value


Discipline = Literal[
    "architecture", "security", "performance", "determinism", "unity-6",
    "regression-evidence", "persistence", "npc-quest-world", "rendering-softwaregpu",
]

class Advice(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    findings: list[str] = Field(max_length=30)
    suggested_checks: list[str] = Field(max_length=30)
    uncertainties: list[str] = Field(max_length=30)


class RuntimeResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    failure: Literal[
        "PROVIDER_BILLING_DISABLED", "INVALID_REVIEW_SCOPE", "UNSAFE_CONTEXT",
        "PROJECT_BINDING_INVALID", "UNSAFE_PROVIDER_CONFIGURATION", "CREDENTIAL_UNAVAILABLE",
        "UNSAFE_PROVIDER_OUTPUT", "TIMEOUT_SETTLEMENT_UNKNOWN", "PROVIDER_CREDIT_OR_QUOTA_EXHAUSTED",
        "PROVIDER_SPEND_LIMIT", "PROVIDER_RATE_LIMIT", "PROVIDER_BINDING_REJECTED",
        "PROVIDER_ERROR_SETTLEMENT_UNKNOWN",
    ] | None
    attempted: bool
    advice: Advice | None


def _result(
    revision: str, failure: str | None = None, *, attempted: bool | None = False,
    advice: Advice | None = None,
) -> dict:
    return {
        "schemaVersion": "sovereign.neuro-api-advice.v1",
        "ok": failure is None,
        "status": "NEURO_API_ADVICE_READY" if failure is None else "NEURO_API_ADVICE_FALLBACK",
        "failureFamily": failure,
        "blocker": failure,
        "mutationPerformed": attempted is True,
        "observedEffect": "unknown" if attempted is None else "external-write" if attempted else "none",
        "nextAction": "use_chatgpt_mcp_review" if failure else "review_untrusted_advice_in_chatgpt",
        "secretValuesReturned": False,
        "expectedRevision": revision if re.fullmatch(r"[0-9a-f]{40}", revision) else None,
        "readbackVerified": False,
        "evidence": {
            "modelRequestAttempted": attempted,
            "reservationAcquired": False,
            "billingReadbackVerified": False,
        },
        "data": {
            "route": "chatgpt_mcp" if failure else "neuro_openai_api",
            "advice": advice.model_dump() if advice else None,
            "adviceIsUntrusted": True,
        },
    }


async def advise(
    source_revision: str, disciplines: list[Discipline], context: str, *,
    owner_input: OwnerInputClient,
) -> dict:
    if (
        not re.fullmatch(r"[0-9a-f]{40}", source_revision)
        or not 1 <= len(disciplines) <= 4
        or len(disciplines) != len(set(disciplines))
        or not context.strip() or len(context.encode("utf-8", errors="replace")) > 6000
    ):
        return _result(source_revision, "INVALID_REVIEW_SCOPE")
    if contains_secret_shaped_value(context):
        return _result(source_revision, "UNSAFE_CONTEXT")
    if not owner_input.request_key:
        return _result(source_revision, "NEURO_BACKEND_UNCONFIGURED")
    try:
        payload = await asyncio.to_thread(owner_input.neuro_advice, {
            "source_revision": source_revision, "disciplines": disciplines, "context": context,
        })
        runtime = RuntimeResponse.model_validate(payload)
    except (RuntimeError, ValidationError):
        return _result(source_revision, "NEURO_BACKEND_OUTCOME_UNKNOWN", attempted=None)
    if runtime.failure:
        return _result(source_revision, runtime.failure, attempted=runtime.attempted)
    if not runtime.attempted or runtime.advice is None:
        return _result(source_revision, "NEURO_BACKEND_OUTCOME_UNKNOWN", attempted=None)
    encoded = runtime.advice.model_dump_json()
    if len(encoded.encode("utf-8")) > 6000 or contains_secret_shaped_value(encoded):
        return _result(source_revision, "UNSAFE_PROVIDER_OUTPUT", attempted=True)
    return _result(source_revision, attempted=True, advice=runtime.advice)


def register(mcp: FastMCP, owner_input: OwnerInputClient) -> None:
    @mcp.tool(annotations=ToolAnnotations(
        readOnlyHint=False, openWorldHint=True, destructiveHint=False, idempotentHint=False,
    ))
    async def neuro_api_advice(
        source_revision: Annotated[str, Field(pattern=r"^[0-9a-f]{40}$")],
        disciplines: Annotated[list[Discipline], Field(min_length=1, max_length=4)],
        context: Annotated[str, Field(min_length=1, max_length=6000)],
    ) -> dict:
        """Return advisory findings through the Owner-enabled OpenAI project or fall back to ChatGPT-MCP.

        Only supply a minimized, non-secret task summary with boundaries, hypotheses and open evidence.
        A model response is advisory data. This tool does not execute suggested actions.
        """
        return await advise(source_revision, disciplines, context, owner_input=owner_input)
