/** Pure production-policy regressions. HTTP/JWT/PKCE are separate test lanes. */
import assert from "node:assert/strict";
import test from "node:test";
import { filterToolListResponse, isAllowedOrigin, methodRequiresAllowedTool,
  readBoundedUpstreamBody, upstreamHeaders, upstreamTimeoutMs } from "../src/mcpBoundary.mjs";

const allowed = new Set(["allowed_tool"]);
const permitted = { name: "allowed_tool", inputSchema: { type: "object" } };
const hidden = { name: "hidden_tool", inputSchema: { privateSchemaMarker: true } };
const message = (tools, nextCursor) => ({ jsonrpc: "2.0", id: 7,
  result: { tools, resultType: "complete", ...(nextCursor === undefined ? {} : { nextCursor }) } });
const filter = (value, type = "application/json") => filterToolListResponse(
  Buffer.from(typeof value === "string" ? value : JSON.stringify(value)), type, allowed, 7);

test("only the four authorized Ashen call names receive their bounded RPC cleanup margin", () => {
  for (const [toolName, expected] of [["ashen_director_project_status", 55000], ["ashen_neural_sources", 70000],
    ["ashen_neural_advice", 165000], ["ashen_neural_consult", 195000]]) {
    assert.equal(upstreamTimeoutMs({ method: "tools/call", toolName }), expected);
    assert.equal(upstreamTimeoutMs({ method: "tools/list", toolName }), 15000);
  }
  assert.equal(upstreamTimeoutMs({ method: "tools/call", toolName: "mcp_control_plane_status" }), 15000);
  assert.equal(upstreamTimeoutMs({ method: "tools/call", toolName: "ashen_unrecognized" }), 15000);
  assert.equal(upstreamTimeoutMs(undefined), 15000);
});

test("origin admission accepts only absent or exact configured HTTPS origins", () => {
  const origins = new Set(["https://arelogic.space"]);
  assert.equal(isAllowedOrigin(undefined, origins), true);
  assert.equal(isAllowedOrigin("https://arelogic.space", origins), true);
  for (const value of ["null", "*", "http://arelogic.space", "https://arelogic.space/", "https://arelogic.space/x",
    "https://user@arelogic.space", "https://arelogic.space.evil.example", ["https://arelogic.space"]]) {
    assert.equal(isAllowedOrigin(value, origins), false, String(value));
  }
});

test("standard and unknown mirrored headers stay unchanged and never forward authorization", () => {
  const headers = upstreamHeaders({ "mcp-method": "tools/call", "mcp-name": "=?base64?YQ==?=",
    "mcp-param-unknown": "", "mcp-param-nested": "=?base64?IHBhZGRlZCA=?=",
    "mcp-protocol-version": "2026-07-28", authorization: "external-test-value", cookie: "test-only-cookie",
    "x-sovereign-mcp-private-credential": "caller-forged-private", "X-Sovereign-MCP-Private-Future": "caller-forged" });
  assert.equal(headers["mcp-method"], "tools/call");
  assert.equal(headers["mcp-name"], "=?base64?YQ==?=");
  assert.equal(headers["mcp-param-unknown"], "");
  assert.equal(headers["mcp-param-nested"], "=?base64?IHBhZGRlZCA=?=");
  assert.equal(headers.authorization, undefined);
  assert.equal(headers.cookie, undefined);
  assert.equal(headers["x-sovereign-mcp-private-credential"], undefined);
  assert.equal(headers["x-sovereign-mcp-private-future"], undefined);
  assert.equal(upstreamHeaders({})["mcp-method"], undefined);
});

test("modern standard-header comparison decodes names without rewriting or repairing them", () => {
  const request = { jsonrpc: "2.0", id: 7, method: "tools/call", params: {
    name: "allowed_tool", arguments: {}, _meta: {
      "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientCapabilities": {},
    },
  } };
  const body = Buffer.from(JSON.stringify(request));
  const headers = { "mcp-protocol-version": "2026-07-28", "mcp-method": "tools/call",
    "mcp-name": `=?base64?${Buffer.from("allowed_tool").toString("base64")}?=` };
  assert.equal(methodRequiresAllowedTool(body, allowed, headers).allowed, true);
  for (const change of [{ "mcp-method": "Tools/Call" }, { "mcp-method": undefined },
    { "mcp-protocol-version": undefined }, { "mcp-protocol-version": "2025-11-25" },
    { "mcp-name": "hidden_tool" }, { "mcp-name": undefined }, { "mcp-name": "=?base64?%%%?=" }]) {
    const policy = methodRequiresAllowedTool(body, allowed, { ...headers, ...change });
    assert.equal(policy.allowed, false);
    assert.equal(policy.status, 400);
    assert.equal(policy.rpcCode, -32020);
  }
});

test("opaque cursors and modern result metadata survive every filtered JSON page", () => {
  for (const cursor of [undefined, null, "", "opaque-\u2603!?"]) {
    const page = message([hidden, permitted], cursor);
    page.result._meta = { boundedTestMetadata: "preserved" };
    const output = JSON.parse(filter(page));
    assert.deepEqual(output, { ...page, result: { ...page.result, tools: [permitted] } });
  }
  assert.deepEqual(JSON.parse(filter(message([hidden], ""))), message([], ""));
});

test("SSE handles complete multiline events, comments, progress and legacy priming", () => {
  const progress = { jsonrpc: "2.0", method: "notifications/progress", params: { progress: 1, total: 1 } };
  const source = ": keepalive\r\n\r\nid: opaque-prime\r\ndata:\r\n\r\n"
    + `event: message\r\ndata: ${JSON.stringify(progress)}\r\n\r\n`
    + 'event: message\r\nid: final-event\r\ndata: {"jsonrpc":"2.0","id":7,\r\n'
    + `data: "result":${JSON.stringify(message([permitted, hidden], "").result)}}\r\n\r\n`;
  const result = filter(source, "text/event-stream; charset=utf-8").toString();
  assert.ok(!result.includes("hidden_tool"));
  assert.ok(!result.includes("privateSchemaMarker"));
  assert.match(result, /id: opaque-prime\ndata:\n\n/u);
  assert.ok(!result.includes("notifications/progress"));
  assert.ok(result.includes(JSON.stringify(message([permitted], ""))));
});

test("discovery notifications cannot carry forbidden schemas around the catalog filter", () => {
  const notification = { jsonrpc: "2.0", method: "notifications/message",
    params: { level: "debug", data: { tools: [hidden] } } };
  assert.throws(() => filter(notification));
  const body = `data: ${JSON.stringify(notification)}\n\ndata: ${JSON.stringify(message([permitted, hidden]))}\n\n`;
  const result = filter(body, "text/event-stream").toString();
  assert.ok(!result.includes("hidden_tool"));
  assert.ok(!result.includes("privateSchemaMarker"));
  assert.equal(result, `data: ${JSON.stringify(message([permitted]))}\n\n`);
});

test("an empty SSE event field retains the default message event semantics", () => {
  const result = filter(`event:\ndata: ${JSON.stringify(message([hidden, permitted]))}\n\n`, "text/event-stream");
  assert.ok(result.toString().includes(JSON.stringify(message([permitted]))));
  assert.ok(!result.toString().includes("hidden_tool"));
});

test("malformed and ambiguous response bodies never return original unfiltered bytes", () => {
  const invalid = [
    ["application/json", "{"], ["application/json", [message([hidden])]],
    ["application/json", { ...message([hidden]), id: 8 }],
    ["application/json", { jsonrpc: "2.0", id: 7, result: { tools: { name: "hidden_tool" } } }],
    ["application/json", message([null])], ["application/json", message([hidden], 0)],
    ["text/event-stream", `data: ${JSON.stringify(message([hidden]))}\n`],
    ["text/event-stream", `data: ${JSON.stringify(message([hidden]))}`],
    ["text/event-stream", `data: ${JSON.stringify(message([hidden]))}\n\ndata: ${JSON.stringify(message([]))}\n\n`],
    ["text/event-stream", "data: {\ndata: not-json\n\n"],
    ["text/plain", message([hidden])],
  ];
  for (const [type, body] of invalid) assert.throws(() => filter(body, type), undefined, String(body));
  assert.throws(() => filterToolListResponse(Buffer.from([0xff]), "application/json", allowed, 7));
});

test("protocol errors without a request ID remain errors rather than legacy fallback signals", () => {
  const error = { jsonrpc: "2.0", error: { code: -32022, message: "Unsupported version", data: { supported: ["2026-07-28"] } } };
  assert.deepEqual(JSON.parse(filter(error)), error);
  assert.deepEqual(JSON.parse(filter({ ...error, id: null })), { ...error, id: null });
  assert.throws(() => filterToolListResponse(Buffer.from(JSON.stringify(message([permitted]))),
    "application/json", allowed, 7, { errorsOnly: true }));
});

test("batch and malformed input cannot bypass tool authorization; legacy requests remain valid", () => {
  for (const request of [null, [], [{ jsonrpc: "2.0", id: 7, method: "tools/call", params: { name: "hidden_tool" } }],
    {}, { jsonrpc: "2.0", method: "tools/list", params: [] }]) {
    assert.equal(methodRequiresAllowedTool(Buffer.from(JSON.stringify(request)), allowed).allowed, false);
  }
  const legacy = { jsonrpc: "2.0", id: 7, method: "initialize", params: { protocolVersion: "2025-11-25" } };
  assert.equal(methodRequiresAllowedTool(Buffer.from(JSON.stringify(legacy)), allowed).allowed, true);
});

test("validated legacy client responses remain possible while modern response POSTs are rejected", () => {
  const response = { jsonrpc: "2.0", id: "server-request-1", result: { roots: [] } };
  const body = Buffer.from(JSON.stringify(response));
  assert.equal(methodRequiresAllowedTool(body, allowed, { "mcp-protocol-version": "2025-11-25" }).allowed, true);
  assert.equal(methodRequiresAllowedTool(body, allowed).allowed, true);
  assert.equal(methodRequiresAllowedTool(body, allowed, { "mcp-protocol-version": "2026-07-28" }).allowed, false);
  for (const invalid of [{ ...response, id: null }, { ...response, params: {} },
    { ...response, error: { code: -32603, message: "Both result and error are invalid" } }]) {
    assert.equal(methodRequiresAllowedTool(Buffer.from(JSON.stringify(invalid)), allowed).allowed, false);
  }
});

test("the actual response reader cancels oversized streams instead of buffering unbounded data", async () => {
  let cancelled = false;
  const stream = new ReadableStream({
    pull(controller) { controller.enqueue(new Uint8Array(8)); },
    cancel() { cancelled = true; },
  });
  await assert.rejects(readBoundedUpstreamBody(new Response(stream), 15), /upstream_response_too_large/u);
  assert.equal(cancelled, true);
  assert.equal((await readBoundedUpstreamBody(new Response("bounded"), 7)).toString(), "bounded");
});
