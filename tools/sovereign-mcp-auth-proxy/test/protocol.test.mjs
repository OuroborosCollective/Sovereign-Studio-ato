/** Real loopback HTTP; upstream and access decisions are explicit test doubles.
 * JWT/PKCE verification remains covered separately. No production-runtime claim.
 */
import assert from "node:assert/strict";
import { createHash, createHmac } from "node:crypto";
import http from "node:http";
import test from "node:test";
import { createServer } from "../src/server.mjs";
import { testContextSigner } from "./support/context.mjs";
import { canonicalMcpHeaders, CONTEXT_HEADER, CONTEXT_VERSION, PRIVATE_HEADER_PREFIX } from "../src/proxyContext.mjs";

const config = {
  resourceUrl: "https://arelogic.space/mcp",
  resourceMetadataUrl: "https://arelogic.space/.well-known/oauth-protected-resource/mcp",
  issuer: "https://issuer.example", authorizationIssuer: "https://arelogic.space",
  jwksUrl: "https://issuer.example/.well-known/jwks.json",
  requiredScope: "sovereign:mcp:use", allowedSubjects: new Set(["test-owner"]),
  allowedTools: new Set(["mcp_control_plane_status"]),
};
const allowed = { name: "mcp_control_plane_status", inputSchema: { type: "object" } };
const forbidden = { name: "repository_push_main", inputSchema: { privateSchemaMarker: true } };
const token = "Bearer external-http-test-token";
const expiresAt = Math.floor(Date.now() / 1000) + 3600;
const requestBody = (method, params = {}) => ({ jsonrpc: "2.0", id: 11, method, params });
const list = (tools, nextCursor) => ({ jsonrpc: "2.0", id: 11,
  result: { tools, resultType: "complete", ...(nextCursor === undefined ? {} : { nextCursor }) } });

async function close(server) {
  server.closeAllConnections();
  await new Promise((resolve, reject) => server.close(error => error ? reject(error) : resolve()));
}
async function withProxy(reply, run, options = {}) {
  const received = [];
  const upstream = http.createServer(async (request, response) => {
    const chunks = [];
    for await (const chunk of request) chunks.push(chunk);
    const body = Buffer.concat(chunks).toString("utf8");
    received.push({ headers: request.headers, body });
    const result = await reply(received.at(-1), received.length);
    response.writeHead(result.status ?? 200, {
      "content-type": result.contentType ?? "application/json", ...result.headers,
    });
    response.end(typeof result.body === "string" ? result.body : JSON.stringify(result.body));
  });
  await new Promise(resolve => upstream.listen(0, "127.0.0.1", resolve));
  const proxyConfig = { ...config, ...options.config,
    upstreamUrl: `http://127.0.0.1:${upstream.address().port}/mcp`,
  };
  const proxy = createServer(proxyConfig, {
    verifyAccessToken: options.verify ?? (async () => ({ ok: true, subject: "test-owner", expiresAt })),
    proxyContextSigner: options.signer === null ? undefined : options.signer ?? testContextSigner(proxyConfig),
  });
  await new Promise(resolve => proxy.listen(0, "127.0.0.1", resolve));
  try {
    await run(`http://127.0.0.1:${proxy.address().port}/mcp`, received);
  } finally {
    await close(proxy);
    await close(upstream);
  }
}
async function post(url, method, params = {}, headers = {}) {
  return fetch(url, { method: "POST", headers: {
    authorization: token, "content-type": "application/json", ...headers,
  }, body: JSON.stringify(requestBody(method, params)) });
}
function parseSse(text) {
  return text.split(/\r?\n\r?\n/u).filter(block => /^data:/mu.test(block)).map(block =>
    JSON.parse(block.split(/\r?\n/u).filter(line => line.startsWith("data:"))
      .map(line => line.slice(5).replace(/^ /u, "")).join("\n")));
}

test("modern MCP headers including unknown parameter headers reach the same upstream unchanged", async () => {
  const headers = {
    "MCP-Protocol-Version": "2026-07-28", "Mcp-Method": "tools/call",
    "Mcp-Name": `=?base64?${Buffer.from(allowed.name).toString("base64")}?=`,
    "Mcp-Param-Project": "=?base64?SGVsbG8sIOS4lueVjA==?=",
    "Mcp-Param-Not-Known-To-Proxy": "preserve-me", "Mcp-Session-Id": "opaque-session",
  };
  const params = { name: allowed.name, arguments: {}, _meta: {
    "io.modelcontextprotocol/protocolVersion": "2026-07-28",
    "io.modelcontextprotocol/clientCapabilities": {},
  } };
  await withProxy(() => ({ body: { jsonrpc: "2.0", id: 11, result: { resultType: "complete", content: [] } } }),
    async (url, received) => {
      const response = await post(url, "tools/call", params, headers);
      assert.equal(response.status, 200);
      await response.text();
      for (const [name, value] of Object.entries(headers)) {
        assert.equal(received[0].headers[name.toLowerCase()], value, name);
      }
      assert.deepEqual(JSON.parse(received[0].body), requestBody("tools/call", params));
      assert.equal(received[0].headers.authorization, undefined, "resource token must not pass to the internal broker");
    });
});

test("modern mismatch and missing-header errors are preserved without synthesizing caller headers", async () => {
  await withProxy(() => ({ body: list([allowed, forbidden]) }),
  async (url, received) => {
    const params = { _meta: { "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientCapabilities": {} } };
    for (const headers of [{ "mcp-method": "server/discover", "mcp-protocol-version": "2026-07-28" }, {}]) {
      const response = await post(url, "tools/list", params, headers);
      assert.equal(response.status, 400);
      assert.equal((await response.json()).error.code, -32020);
    }
    assert.equal(received.length, 0);
  });
});

test("upstream modern version errors keep their status and protocol code", async () => {
  const error = { jsonrpc: "2.0", id: null, error: { code: -32022,
    message: "External version fixture", data: { supported: ["2026-07-28"] } } };
  await withProxy(() => ({ status: 400, body: error }), async url => {
    const response = await post(url, "tools/list", {}, { "mcp-protocol-version": "2099-01-01" });
    assert.equal(response.status, 400);
    assert.deepEqual(await response.json(), error);
  });
});

test("upstream HTTP rejections preserve their status while unsafe error bodies reveal no schemas", async () => {
  for (const rejection of [
    { status: 400, body: { error: "Unsupported protocol version", tools: [forbidden] } },
    { status: 401, body: "" },
    { status: 403, contentType: "text/plain", body: "Forbidden: privateSchemaMarker" },
    { status: 403, body: list([allowed, forbidden]) },
    { status: 307, headers: { location: "https://unrelated-upstream.example/mcp" }, body: "" },
  ]) {
    await withProxy(() => rejection, async url => {
      const response = await post(url, "tools/list");
      assert.equal(response.status, rejection.status);
      assert.deepEqual(await response.json(), { error: "upstream_request_rejected" });
    });
  }
});

test("legacy initialization does not gain invented modern request headers", async () => {
  await withProxy(() => ({ body: { jsonrpc: "2.0", id: 11,
    result: { protocolVersion: "2025-11-25", capabilities: { tools: {} } } } }),
  async (url, received) => {
    const response = await post(url, "initialize", { protocolVersion: "2025-11-25", capabilities: {} },
      { "mcp-protocol-version": "2025-11-25" });
    assert.equal(response.status, 200);
    await response.text();
    assert.equal(received[0].headers["mcp-protocol-version"], "2025-11-25");
    assert.equal(received[0].headers["mcp-method"], undefined);
    assert.equal(received[0].headers["mcp-name"], undefined);
  });
});

test("legacy client JSON-RPC responses pass through without becoming tool calls", async () => {
  await withProxy(() => ({ status: 202 }), async (url, received) => {
    const body = { jsonrpc: "2.0", id: "external-server-request", result: { roots: [] } };
    const response = await fetch(url, { method: "POST", headers: { authorization: token,
      "content-type": "application/json", "mcp-protocol-version": "2025-11-25" }, body: JSON.stringify(body) });
    assert.equal(response.status, 202);
    assert.equal(await response.text(), "");
    assert.deepEqual(JSON.parse(received[0].body), body);
  });
});

test("foreign, null, malformed and non-origin URLs are rejected before broker access", async () => {
  await withProxy(() => ({ body: list([allowed, forbidden]) }), async (url, received) => {
    for (const origin of ["https://attacker.example", "https://arelogic.space.evil.example", "null",
      "https://arelogic.space/path", "https://arelogic.space/", "https://arelogic.space, https://attacker.example"]) {
      const response = await post(url, "tools/list", {}, { origin });
      assert.equal(response.status, 403, origin);
      assert.equal((await response.json()).error, "origin_not_allowed");
    }
    assert.equal(received.length, 0);
  });
});

test("absent Origin and exact explicitly allowed origins preserve authenticated access", async () => {
  await withProxy(() => ({ body: list([allowed]) }), async (url, received) => {
    for (const headers of [{}, { origin: "https://arelogic.space" }, { origin: "https://chatgpt.com" }]) {
      const response = await post(url, "tools/list", {}, headers);
      assert.equal(response.status, 200);
      assert.deepEqual((await response.json()).result.tools, [allowed]);
    }
    assert.equal(received.length, 3);
  }, { config: { allowedOrigins: new Set(["https://arelogic.space", "https://chatgpt.com"]) } });
});

test("every authorized page is filtered while opaque empty and null cursors remain unchanged", async () => {
  const cursors = [undefined, "", "opaque-!\u2603"];
  const pages = [list([forbidden], ""), list([allowed, forbidden], cursors[2]), list([], null)];
  await withProxy((_request, number) => ({ body: pages[number - 1] }), async (url, received) => {
    const discovered = [];
    let cursor;
    for (let page = 0; page < 3; page += 1) {
      const response = await post(url, "tools/list", cursor === undefined ? {} : { cursor });
      assert.equal(response.status, 200);
      const text = await response.text();
      assert.ok(!text.includes(forbidden.name));
      assert.ok(!text.includes("privateSchemaMarker"));
      const result = JSON.parse(text).result;
      assert.equal(result.resultType, "complete");
      assert.equal(result.nextCursor, pages[page].result.nextCursor);
      discovered.push(...result.tools);
      cursor = result.nextCursor;
    }
    assert.deepEqual(discovered, [allowed]);
    assert.deepEqual(received.map(row => JSON.parse(row.body).params.cursor), cursors);
  });
});

test("multiline SSE data is parsed as one JSON message before protected schemas are filtered", async () => {
  const sse = 'event: message\r\nid: opaque-event\r\ndata: {"jsonrpc":"2.0","id":11,\r\n'
    + `data: "result":${JSON.stringify(list([allowed, forbidden], "").result)}}\r\n\r\n`;
  await withProxy(() => ({ contentType: "text/event-stream; charset=utf-8", body: sse }), async url => {
    const response = await post(url, "tools/list");
    assert.equal(response.status, 200);
    const body = await response.text();
    assert.ok(!body.includes(forbidden.name), "multiline data must not bypass filtering");
    assert.ok(!body.includes("privateSchemaMarker"));
    assert.deepEqual(parseSse(body), [list([allowed], "")]);
    assert.match(body, /id: opaque-event/u);
  });
});

test("SSE discovery notifications cannot disclose a forbidden schema outside the tools array", async () => {
  const notification = { jsonrpc: "2.0", method: "notifications/message",
    params: { level: "debug", data: { tools: [forbidden] } } };
  const sse = `data: ${JSON.stringify(notification)}\n\ndata: ${JSON.stringify(list([allowed, forbidden]))}\n\n`;
  await withProxy(() => ({ contentType: "text/event-stream", body: sse }), async url => {
    const response = await post(url, "tools/list");
    assert.equal(response.status, 200);
    const text = await response.text();
    assert.ok(!text.includes(forbidden.name));
    assert.ok(!text.includes("privateSchemaMarker"));
    assert.deepEqual(parseSse(text), [list([allowed])]);
  });
});

test("malformed JSON, SSE, catalog shapes and unexpected response IDs fail closed", async () => {
  const cases = [
    ["application/json", '{"result":{"tools":[{"name":"repository_push_main"}]}'],
    ["application/json", JSON.stringify({ jsonrpc: "2.0", id: 11, result: { tools: { name: forbidden.name } } })],
    ["application/json", JSON.stringify({ ...list([forbidden]), id: 99 })],
    ["application/json", JSON.stringify([list([forbidden])])],
    ["text/event-stream", 'data: {"result":{"tools":[{"name":"repository_push_main"}]}\n\n'],
    ["text/event-stream", `data: ${JSON.stringify(list([forbidden]))}`],
    ["text/plain", JSON.stringify(list([forbidden]))],
  ];
  for (const [contentType, body] of cases) {
    await withProxy(() => ({ contentType, body }), async url => {
      const response = await post(url, "tools/list");
      assert.equal(response.status, 502, `${contentType}: ${body}`);
      const result = await response.text();
      assert.ok(!result.includes(forbidden.name));
      assert.deepEqual(JSON.parse(result), { error: "upstream_unavailable" });
    });
  }
});

test("batch and malformed request envelopes cannot bypass the tool allowlist", async () => {
  await withProxy(() => ({ body: { jsonrpc: "2.0", id: 11, result: {} } }), async (url, received) => {
    for (const body of [[requestBody("tools/call", { name: forbidden.name })], null, {},
      { jsonrpc: "2.0", method: 7 }, { jsonrpc: "2.0", method: "tools/list", params: [] }]) {
      const response = await fetch(url, { method: "POST", headers: { authorization: token }, body: JSON.stringify(body) });
      assert.equal(response.status, 400);
      await response.text();
    }
    assert.equal(received.length, 0);
  });
});

test("protected discovery is checked again on every page and denial reveals no schema", async () => {
  let valid = true;
  await withProxy(() => ({ body: list([allowed, forbidden], "continuation") }), async (url, received) => {
    const first = await post(url, "tools/list");
    assert.equal(first.status, 200);
    await first.text();
    valid = false;
    for (const method of ["tools/list", "server/discover"]) {
      const response = await post(url, method, { cursor: "continuation" });
      assert.equal(response.status, 401);
      assert.match(response.headers.get("www-authenticate"), /resource_metadata=/u);
      assert.deepEqual(await response.json(), { error: "unauthorized" });
    }
    assert.equal(received.length, 1);
  }, { verify: async () => ({ ok: valid, subject: valid ? "test-owner" : undefined, expiresAt }) });
});

test("only a fresh signed verified-principal context reaches the broker, never caller context headers", async () => {
  await withProxy(() => ({ body: list([allowed]) }), async (url, received) => {
    for (let attempt = 0; attempt < 2; attempt += 1) {
      const response = await post(url, "tools/list", {}, {
        [CONTEXT_HEADER]: "caller-forged-owner-grant", [`${CONTEXT_HEADER}-extra`]: "caller-forged",
        "mcp-protocol-version": "2025-11-25", "mcp-param-future": "preserve-me==",
      });
      assert.equal(response.status, 200);
      await response.text();
    }
    const identifiers = [];
    for (const observed of received) {
      const [encoded, signature] = observed.headers[CONTEXT_HEADER].split(".");
      const payload = JSON.parse(Buffer.from(encoded, "base64url").toString("utf8"));
      const syntheticKey = Uint8Array.from({ length: 32 }, (_, index) => index);
      assert.equal(signature, createHmac("sha256", syntheticKey)
        .update(`${CONTEXT_VERSION}.${encoded}`, "ascii").digest("base64url"));
      assert.equal(payload.sub, "test-owner");
      assert.equal(payload.iss, config.issuer);
      assert.equal(payload.aud, config.resourceUrl);
      assert.equal(payload.kind, "proxy");
      assert.deepEqual(payload.grant, { tools: [allowed.name], resources: [], resourceTemplates: [], prompts: [] });
      assert.equal(payload.body_sha256, createHash("sha256").update(observed.body).digest("hex"));
      assert.equal(payload.headers_sha256, createHash("sha256").update(canonicalMcpHeaders(observed.headers)).digest("hex"));
      assert.equal(payload.exp - payload.iat, 30);
      identifiers.push(payload.jti);
      assert.equal(observed.headers[`${CONTEXT_HEADER}-extra`], undefined);
      assert.equal(observed.headers.authorization, undefined);
    }
    assert.notEqual(identifiers[0], identifiers[1]);
  });
});

test("missing signing key blocks protected forwarding while public OAuth discovery remains available", async () => {
  await withProxy(() => ({ body: list([allowed]) }), async (url, received) => {
    const metadata = new URL(url);
    metadata.pathname = "/.well-known/oauth-protected-resource/mcp";
    const discovery = await fetch(metadata);
    assert.equal(discovery.status, 200);
    assert.equal((await discovery.json()).resource, config.resourceUrl);
    for (const method of ["initialize", "tools/list"]) {
      const response = await post(url, method);
      assert.equal(response.status, 503);
      assert.deepEqual(await response.json(), { error: "proxy_context_unavailable" });
    }
    assert.equal(received.length, 0);
  }, { signer: null });
});

test("a caller-provided context never bypasses FusionAuth rejection", async () => {
  await withProxy(() => ({ body: list([allowed, forbidden]) }), async (url, received) => {
    const response = await post(url, "tools/list", {}, { [CONTEXT_HEADER]: "caller-forged-owner-grant" });
    assert.equal(response.status, 401);
    assert.deepEqual(await response.json(), { error: "unauthorized" });
    assert.equal(received.length, 0);
  }, { verify: async () => ({ ok: false, reason: "verification_failed" }) });
});

test("public OAuth ingress denies private transport credentials and all reserved private-header variants", async () => {
  await withProxy(() => ({ body: list([allowed, forbidden]) }), async (url, received) => {
    for (const name of [`${PRIVATE_HEADER_PREFIX}credential`, `${PRIVATE_HEADER_PREFIX}future`, "X-Sovereign-MCP-Private-Credential"]) {
      const response = await post(url, "tools/list", {}, {
        [name]: "explicit-invalid-private-credential", [CONTEXT_HEADER]: "caller-forged-context",
      });
      assert.equal(response.status, 403);
      assert.deepEqual(await response.json(), { error: "private_credential_not_allowed" });
    }
    assert.equal(received.length, 0);
  });
});
