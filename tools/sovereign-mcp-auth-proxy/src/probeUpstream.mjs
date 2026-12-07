/** Existing proxy routing probe: initialize and check any advertised tool catalog. */
import { pathToFileURL } from "node:url";
import { readBoundedUpstreamBody } from "./mcpBoundary.mjs";
import { CONTEXT_HEADER, readProtectedContextKey, signProxyContext } from "./proxyContext.mjs";

export const HEALTH_ISSUER = "urn:sovereign:proxy-health";
export const HEALTH_SUBJECT = "proxy-upstream-health";
const VERSION = "2025-11-25";
const SERVER_NAME = "Sovereign ChatGPT Operator";
const fail = () => { throw new Error("proxy_upstream_probe_failed"); };

export function loadProbeConfig(environment = process.env) {
  try {
    const resource = new URL(environment.MCP_RESOURCE_URL);
    const upstream = new URL(environment.MCP_UPSTREAM_URL);
    if (resource.protocol !== "https:" || !["http:", "https:"].includes(upstream.protocol)
        || [resource, upstream].some(url => url.username || url.password || url.search || url.hash)
        || resource.pathname.replace(/\/$/u, "") !== "/mcp" || upstream.pathname !== "/mcp") fail();
    return { resourceUrl: resource.toString().replace(/\/$/u, ""), upstreamUrl: upstream.toString(),
      keyFile: environment.MCP_PROXY_CONTEXT_KEY_FILE };
  } catch {
    fail();
  }
}

export async function probeUpstream(config) {
  try {
    const body = Buffer.from(JSON.stringify({ jsonrpc: "2.0", id: 1, method: "initialize", params: {
      protocolVersion: VERSION, capabilities: {},
      clientInfo: { name: "sovereign-proxy-readback", version: "2" },
    } }));
    const headers = { "content-type": "application/json", accept: "application/json, text/event-stream",
      "mcp-protocol-version": VERSION };
    headers[CONTEXT_HEADER] = signProxyContext({ issuer: HEALTH_ISSUER, resource: config.resourceUrl,
      subject: HEALTH_SUBJECT, grant: { tools: [], resources: [], resourceTemplates: [], prompts: [] },
      body, headers }, readProtectedContextKey(config.keyFile));
    const response = await fetch(config.upstreamUrl, {
      method: "POST", headers, body, redirect: "manual", signal: AbortSignal.timeout(8_000),
    });
    if (response.status !== 200 || response.headers.get("content-type")?.split(";", 1)[0].trim().toLowerCase() !== "application/json") {
      await response.body?.cancel();
      fail();
    }
    const bytes = await readBoundedUpstreamBody(response, 65_536);
    const message = JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(bytes));
    const capabilities = message?.result?.capabilities;
    if (message?.jsonrpc !== "2.0" || message.id !== 1 || Object.hasOwn(message, "error")
        || Object.hasOwn(message, "method") || Object.hasOwn(message, "params")
        || message.result?.protocolVersion !== VERSION || message.result?.serverInfo?.name !== SERVER_NAME
        || capabilities === null || typeof capabilities !== "object" || Array.isArray(capabilities)
        || Object.hasOwn(message.result, "instructions")
        || ["resources", "prompts"].some(name => Object.hasOwn(capabilities, name))
        || ["tools", "resources", "resourceTemplates", "prompts"].some(name => Object.hasOwn(message.result, name))) fail();
    if (Object.hasOwn(capabilities, "tools")) {
      const listBody = Buffer.from(JSON.stringify({ jsonrpc: "2.0", id: 2, method: "tools/list", params: {} }));
      const listHeaders = { "content-type": "application/json", accept: "application/json", "mcp-protocol-version": VERSION };
      listHeaders[CONTEXT_HEADER] = signProxyContext({ issuer: HEALTH_ISSUER, resource: config.resourceUrl,
        subject: HEALTH_SUBJECT, grant: { tools: [], resources: [], resourceTemplates: [], prompts: [] },
        body: listBody, headers: listHeaders }, readProtectedContextKey(config.keyFile));
      const listResponse = await fetch(config.upstreamUrl, { method: "POST", headers: listHeaders, body: listBody, redirect: "manual", signal: AbortSignal.timeout(8_000) });
      if (listResponse.status !== 200 || listResponse.headers.get("content-type")?.split(";", 1)[0].trim().toLowerCase() !== "application/json") {
        await listResponse.body?.cancel();
        fail();
      }
      const listBytes = await readBoundedUpstreamBody(listResponse, 65_536);
      const listMessage = JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(listBytes));
      const catalog = listMessage?.result;
      if (listMessage?.jsonrpc !== "2.0" || listMessage.id !== 2
          || ["error", "method", "params"].some(name => Object.hasOwn(listMessage, name))
          || !Array.isArray(catalog?.tools) || catalog.tools.length !== 0
          || (catalog.nextCursor !== undefined && catalog.nextCursor !== null)
          || (catalog.resultType !== undefined && catalog.resultType !== "complete")
          || ["instructions", "resources", "resourceTemplates", "prompts"].some(name => Object.hasOwn(catalog, name))) fail();
    }
    return { ok: true, protocol_version: VERSION, server_name: SERVER_NAME };
  } catch {
    fail();
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    if (process.argv.length !== 2) fail();
    console.log(JSON.stringify(await probeUpstream(loadProbeConfig())));
  } catch {
    console.log(JSON.stringify({ ok: false, error: "proxy_upstream_probe_failed" }));
    process.exitCode = 1;
  }
}
