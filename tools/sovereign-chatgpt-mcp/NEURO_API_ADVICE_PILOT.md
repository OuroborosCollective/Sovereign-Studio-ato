# Neuro API advisory pilot

The Sovott MCP tool `neuro_api_advice` accepts an exact source SHA, one to four disciplines and up to 6,000 UTF-8 bytes of minimized, non-secret context. ChatGPT evaluates the returned findings and uses its existing MCP review when the API path is unavailable.

The backend uses Agents SDK 0.18.2 for one GPT-5.4 mini Responses turn at the default service tier. It caps output at 640 tokens and disables tools, sessions, handoffs, response storage, tracing and automatic retries. Advice has no execution authority. The response records whether inference was attempted. Usage and settlement require independent evidence from OpenAI.

## Owner configuration

Use the existing authenticated Owner widget with the `neuro_openai_api_key` target to store a dedicated inference key. The backend reads the key from its protected 0600 file for each admitted call. Saving or rotating it cannot start inference. The MCP forwards the minimized review scope over the authenticated internal backend channel and receives structured advice and fixed outcomes.

Set `SOVEREIGN_NEURO_OPENAI_PROJECT_ID` in the existing backend environment to the intended project. Set `SOVEREIGN_NEURO_OPENAI_ORG_ID` if the key requires a specific organization header. After the Owner has configured the OpenAI project spending control and approved billable inference, set `SOVEREIGN_NEURO_OPENAI_PROVIDER_BILLING=1`. The pilot defaults to disabled. At runtime, OpenAI evaluates the key for the explicitly configured project and can reject the call. Unset the opt-in to disable inference again.

Sovott delegates budget enforcement to OpenAI and accepts an eligible request even when the account has no free credits. OpenAI can enforce a project hard spend limit. Spend alerts send notifications. Hard limits can take time to take effect and the recorded spend can slightly exceed the cap. Verify the actual project limit in the OpenAI dashboard before activation.

After both revisions are deployed and read back, run one minimal authorized canary and check its usage independently in OpenAI. If the API or backend times out, the charge outcome may be unknown. The adapter makes no automatic retry.

References are the [GPT-5.4 mini model documentation](https://developers.openai.com/api/docs/models/gpt-5.4-mini), [API key guidance](https://developers.openai.com/api/docs/guides/api-keys), and [OpenAI spend limits](https://developers.openai.com/api/docs/guides/spend-limits).
