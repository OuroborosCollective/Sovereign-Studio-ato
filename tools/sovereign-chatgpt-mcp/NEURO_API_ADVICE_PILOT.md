# Neuro API advisory pilot

The Sovott MCP tool `neuro_api_advice` takes an exact source SHA, one to four relevant disciplines and up to 6,000 UTF-8 bytes of minimized task context. Send only a bounded summary of affected boundaries, hypotheses and missing evidence. In ChatGPT, use the existing discipline review and MCP tools when the result routes to `chatgpt_mcp`. Treat model findings as advisory data and independently verify them before taking action.

The Agents SDK 0.18.2 adapter uses one synchronous Responses turn with no model tools, handoffs, session or automatic retries. It uses GPT-6.1 Terra at the default service tier, disables tracing and response storage, caps output at 640 tokens and prices the full 1,050,000-token input window at uncached rates. At the published USD 1 and USD 5 per million input and output tokens, respectively, this upper bound is USD 1.0532. The gate requires fresh, project- and key-bound prices and never uses this example as billing evidence.

## Owner input

After the reviewed revision is deployed to both the MCP and Sovereign backend, use the existing `owner_approval_request_create` widget with `target_id=neuro_openai_api_key`. Open the authenticated Sovereign HTTPS page from that widget and enter the dedicated inference-only project key there. The backend stores it in its existing protected Owner directory with mode 0600. `owner_approval_request_status` returns the request lifecycle metadata. A consumed request confirms storage. The MCP process receives no key and storing one never triggers a call.

## Free-credit admission

The production launcher currently binds no billing authority, so every otherwise valid tool invocation falls back to ChatGPT-MCP. Any future server adapter must independently verify the protected organization, actual project and key association, and obtain fresh grant-only coverage through a provider-backed spending boundary. It must atomically reserve the complete request ceiling against both free grants and the USD 20 monthly limit across callers, detect duplicates, and preserve holds after timeout or process loss until independent settlement. Neither a screenshot nor an alert or a delayed spend cutoff provides this guarantee. Admission uses UTC billing buckets and rejects requests whose execution window crosses a month boundary.

The real SDK tests substitute only the upstream HTTP and billing-authority boundaries. Test results establish behavior at those interfaces. They supply no live funding or billing evidence. A real canary requires an independently verified free-only admission adapter and an installed revision. Keep the existing review route until then.

Official references: [GPT-6.1 Terra](https://developers.openai.com/api/docs/models/gpt-6.1-terra), [spend limits](https://developers.openai.com/api/docs/guides/spend-limits), [prepaid billing](https://help.openai.com/en/articles/8264644-what-is-prepaid-billing).
