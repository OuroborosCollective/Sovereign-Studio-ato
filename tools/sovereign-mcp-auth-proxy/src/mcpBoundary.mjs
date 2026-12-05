/** Transport policy for the existing authenticated broker, without OAuth state. */
const plainObject = value => value !== null && typeof value === "object" && !Array.isArray(value);
const fail = () => { throw new Error("invalid_upstream_mcp_response"); };
const ASHEN_TIMEOUT_MS = new Map([
  ["ashen_director_project_status", 55_000], ["ashen_neural_sources", 70_000],
  ["ashen_neural_advice", 165_000], ["ashen_neural_consult", 195_000],
]);

export function upstreamTimeoutMs(policy) {
  return policy?.method === "tools/call" ? ASHEN_TIMEOUT_MS.get(policy.toolName) ?? 15_000 : 15_000;
}

export function isAllowedOrigin(origin, allowedOrigins) {
  if (origin === undefined) return true;
  if (typeof origin !== "string") return false;
  try {
    const parsed = new URL(origin);
    return parsed.protocol === "https:" && parsed.origin === origin && allowedOrigins.has(origin);
  } catch {
    return false;
  }
}

export function upstreamHeaders(incoming) {
  const headers = {
    "content-type": incoming["content-type"] || "application/json",
    accept: incoming.accept || "application/json, text/event-stream",
  };
  const explicit = new Set(["mcp-session-id", "mcp-protocol-version", "last-event-id", "mcp-method", "mcp-name"]);
  for (const [rawName, value] of Object.entries(incoming)) {
    const name = rawName.toLowerCase();
    if ((explicit.has(name) || name.startsWith("mcp-param-")) && typeof value === "string") {
      // These mirror the caller's body. Never synthesize or repair their values.
      headers[name] = value;
    }
  }
  return headers;
}

function decodedHeader(value) {
  if (typeof value !== "string" || !value || !/^[\x20-\x7e\t]+$/u.test(value)) throw new Error("header_mismatch");
  if (value.startsWith("=?base64?") && value.endsWith("?=")) {
    const encoded = value.slice(9, -2);
    const bytes = Buffer.from(encoded, "base64");
    if (bytes.toString("base64") !== encoded) throw new Error("header_mismatch");
    return new TextDecoder("utf-8", { fatal: true }).decode(bytes);
  }
  return value;
}

function modernHeadersMatch(request, headers) {
  const bodyVersion = request.params?._meta?.["io.modelcontextprotocol/protocolVersion"];
  const headerVersion = headers["mcp-protocol-version"];
  if (bodyVersion !== "2026-07-28" && headerVersion !== "2026-07-28") return true;
  // Missing per-request metadata is still rejected by the upstream protocol
  // owner. Existing fields may never contradict their mirrored headers here.
  if (typeof headerVersion !== "string" || (bodyVersion !== undefined && bodyVersion !== headerVersion)
      || headers["mcp-method"] !== request.method) return false;
  const nameField = request.method === "resources/read" ? "uri"
    : ["tools/call", "prompts/get"].includes(request.method) ? "name" : null;
  if (nameField) {
    try {
      return typeof request.params?.[nameField] === "string"
        && decodedHeader(headers["mcp-name"]) === request.params[nameField];
    } catch {
      return false;
    }
  }
  return true;
}

export function methodRequiresAllowedTool(body, allowedTools, headers = {}) {
  let request;
  try {
    request = JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(body));
  } catch {
    return { allowed: false, status: 400, code: "invalid_json" };
  }
  if (plainObject(request) && request.jsonrpc === "2.0" && !Object.hasOwn(request, "method")
      && !Object.hasOwn(request, "params") && headers["mcp-protocol-version"] !== "2026-07-28"
      && (typeof request.id === "string" || Number.isSafeInteger(request.id))) {
    const result = Object.hasOwn(request, "result"), error = Object.hasOwn(request, "error");
    if (result !== error && (!error || (plainObject(request.error)
        && Number.isInteger(request.error.code) && typeof request.error.message === "string"))) {
      // The legacy protocol permits client responses to server requests. These
      // cannot be treated as tools/call, and remain owned by the upstream SDK.
      return { allowed: true, requestId: request.id };
    }
  }
  if (!plainObject(request) || request.jsonrpc !== "2.0" || typeof request.method !== "string"
      || !request.method || (request.params !== undefined && !plainObject(request.params))) {
    return { allowed: false, status: 400, code: "invalid_mcp_request" };
  }
  if (!modernHeadersMatch(request, headers)) {
    return { allowed: false, status: 400, code: "header_mismatch", rpcCode: -32020, requestId: request.id };
  }
  if (request.method !== "tools/call") return { allowed: true, method: request.method, requestId: request.id };
  const toolName = request.params?.name;
  if (typeof toolName !== "string" || !allowedTools.has(toolName)) {
    return { allowed: false, status: 403, code: "tool_not_allowed" };
  }
  return { allowed: true, method: request.method, requestId: request.id, toolName };
}

function filterMessage(message, allowedTools, requestId, errorsOnly = false) {
  if (!plainObject(message) || message.jsonrpc !== "2.0") fail();
  if (typeof message.method === "string" && message.method.startsWith("notifications/")
      && !Object.hasOwn(message, "id") && !Object.hasOwn(message, "result")
      && !Object.hasOwn(message, "error")
      && (message.params === undefined || plainObject(message.params))) {
    return { message, response: false };
  }
  if (Object.hasOwn(message, "method")) fail();
  if (Object.hasOwn(message, "error")) {
    if (Object.hasOwn(message, "result") || !plainObject(message.error)
        || !Number.isInteger(message.error.code) || typeof message.error.message !== "string"
        || (Object.hasOwn(message, "id") && message.id !== null && message.id !== requestId)) fail();
    return { message, response: true };
  }
  if (errorsOnly) fail();
  if (!Object.hasOwn(message, "id") || message.id !== requestId) fail();
  const result = message.result;
  if (!plainObject(result) || !Array.isArray(result.tools)
      || (result.resultType !== undefined && result.resultType !== "complete")
      || (result.nextCursor !== undefined && result.nextCursor !== null && typeof result.nextCursor !== "string")) fail();
  for (const tool of result.tools) {
    if (!plainObject(tool) || typeof tool.name !== "string" || !tool.name) fail();
  }
  return { response: true, message: { ...message, result: {
    ...result, tools: result.tools.filter(tool => allowedTools.has(tool.name)),
  } } };
}

export function filterToolListResponse(body, contentType, allowedTools, requestId, { errorsOnly = false } = {}) {
  const text = new TextDecoder("utf-8", { fatal: true }).decode(body);
  const mediaType = contentType.split(";", 1)[0].trim().toLowerCase();
  if (mediaType === "application/json") {
    const filtered = filterMessage(JSON.parse(text), allowedTools, requestId, errorsOnly);
    if (!filtered.response) fail();
    return Buffer.from(JSON.stringify(filtered.message));
  }
  if (mediaType !== "text/event-stream") fail();

  // SSE joins all data fields in an event with LF before JSON is parsed. Parsing
  // lines separately would return malformed fragments and leak the full catalog.
  const lines = text.split(/\r\n|\r|\n/u);
  const trailing = lines.pop();
  let data = [], metadata = [], responses = 0;
  const output = [];
  for (const line of lines) {
    if (line === "") {
      if (data.length) {
        const joined = data.join("\n");
        if (joined === "" && metadata.some(line => line.startsWith("id: "))) {
          // Legacy 2025-11-25 permits an empty-data event to prime resumption.
          output.push([...metadata, "data:", "", ""].join("\n"));
        } else {
          const filtered = filterMessage(JSON.parse(joined), allowedTools, requestId, errorsOnly);
          if (filtered.response) {
            responses += 1;
            output.push([...metadata, `data: ${JSON.stringify(filtered.message)}`, "", ""].join("\n"));
          }
          // Protected discovery authorizes the filtered catalog. Notification
          // payloads could otherwise expose forbidden schemas outside tools[].
        }
      }
      data = [];
      metadata = [];
      continue;
    }
    if (line.startsWith(":")) continue; // Comments carry no MCP event.
    const colon = line.indexOf(":");
    const field = colon < 0 ? line : line.slice(0, colon);
    const value = colon < 0 ? "" : line.slice(colon + 1).replace(/^ /u, "");
    if (field === "data") data.push(value);
    else if (field === "event") {
      if (value !== "" && value !== "message") fail();
      metadata.push(`event: ${value}`);
    } else if (field === "id") {
      if (value.includes("\0") || value.length > 4096) fail();
      metadata.push(`id: ${value}`);
    } else if (field === "retry") {
      if (!/^[0-9]+$/u.test(value)) fail();
      metadata.push(`retry: ${value}`);
    }
    // Unknown SSE fields are ignored by EventSource, never copied as raw data.
  }
  if (trailing !== "" || data.length || responses !== 1) fail();
  return Buffer.from(output.join(""));
}

export async function readBoundedUpstreamBody(response, limit) {
  if (!response.body) return Buffer.alloc(0);
  const chunks = [];
  let size = 0;
  for await (const chunk of response.body) {
    size += chunk.byteLength;
    if (size > limit) throw new Error("upstream_response_too_large");
    chunks.push(Buffer.from(chunk));
  }
  return Buffer.concat(chunks, size);
}
