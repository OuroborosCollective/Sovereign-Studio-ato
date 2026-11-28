import asyncio

import launcher
from owner_input_client import ALLOWED_TARGETS


def test_neuro_advice_is_a_registered_external_effect_and_falls_back():
    registry = {tool.name: tool for tool in asyncio.run(launcher.mcp.list_tools())}
    tool = registry["neuro_api_advice"]
    assert tool.annotations.openWorldHint is True
    assert tool.annotations.readOnlyHint is False
    assert not set(tool.inputSchema["properties"]) & {"api_key", "billing_evidence", "project_id"}
    assert tool.outputSchema
    result = asyncio.run(launcher.mcp._tool_manager.call_tool(
        tool.name, {"source_revision": "a" * 40, "disciplines": ["architecture"], "context": "Review the change."}
    ))
    assert result["data"]["route"] == "chatgpt_mcp"
    assert result["observedEffect"] == "none"
    assert result["evidence"]["modelRequestAttempted"] is False


def test_existing_owner_widget_client_accepts_the_dedicated_target():
    assert ALLOWED_TARGETS["neuro_openai_api_key"] == "Neuro OpenAI API-Key"
