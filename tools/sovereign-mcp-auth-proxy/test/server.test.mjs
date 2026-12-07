import assert from "node:assert/strict";
import http from "node:http";
import test from "node:test";
import { createServer } from "../src/server.mjs";
import { testContextSigner } from "./support/context.mjs";

const config = {
  listenHost: "127.0.0.1",
  port: 0,
  resourceUrl: "https://arelogic.space/mcp",
  resourceMetadataUrl: "https://arelogic.space/.well-known/oauth-protected-resource/mcp",
  issuer: "https://issuer.example",
  authorizationIssuer: "https://oauth-bridge.example",
  jwksUrl: "https://issuer.example/.well-known/jwks.json",
  upstreamUrl: "http://broker.internal:8090/mcp",
  requiredScope: "sovereign:mcp:use",
  allowedSubjects: new Set(["approved-owner"]),
  allowedTools: new Set(["mcp_control_plane_status"]),
};

async function withServer(options, run) {
  const server = createServer(config, { proxyContextSigner: testContextSigner(config), ...options });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const { port } = server.address();
  try {
    await run(`http://127.0.0.1:${port}`);
  } finally {
    await new Promise((resolve, reject) => server.close((error) => error ? reject(error) : resolve()));
  }
}

function mcp(method, params = {}) {
  return JSON.stringify({ jsonrpc: "2.0", id: 1, method, params });
}

test("liefert die Protected-Resource-Metadaten ohne Brokerkontakt", async () => {
  let forwarded = 0;
  await withServer({
    verifyAccessToken: async () => ({ ok: false }),
    forward: async () => { forwarded += 1; throw new Error("must not run"); },
  }, async (base) => {
    const response = await fetch(`${base}/.well-known/oauth-protected-resource/mcp`);
    assert.equal(response.status, 200);
    assert.deepEqual(await response.json(), {
      resource: "https://arelogic.space/mcp",
      authorization_servers: ["https://oauth-bridge.example"],
      scopes_supported: ["sovereign:mcp:use"],
    });
    assert.equal(forwarded, 0);
  });
});

test("weist unauthentisierte MCP-Anfragen vor dem Broker mit einer OAuth-Challenge ab", async () => {
  let forwarded = 0;
  await withServer({
    verifyAccessToken: async () => ({ ok: false, reason: "missing_or_malformed" }),
    forward: async () => { forwarded += 1; throw new Error("must not run"); },
  }, async (base) => {
    const response = await fetch(`${base}/mcp`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: mcp("initialize", { protocolVersion: "2025-03-26", capabilities: {}, clientInfo: { name: "test", version: "1" } }),
    });
    assert.equal(response.status, 401);
    assert.match(response.headers.get("www-authenticate"), /resource_metadata="https:\/\/arelogic\.space\/\.well-known\/oauth-protected-resource\/mcp"/u);
    assert.deepEqual(await response.json(), { error: "unauthorized" });
    assert.equal(forwarded, 0);
  });
});

test("filtert die Toolinventur auf die explizite Freigabeliste", async () => {
  await withServer({
    verifyAccessToken: async () => ({ ok: true, subject: "approved-owner", expiresAt: Math.floor(Date.now() / 1000) + 3600 }),
    forward: async () => ({
      upstream: new Response(null, { status: 200, headers: { "content-type": "application/json", "mcp-session-id": "opaque-session" } }),
      responseBody: Buffer.from(JSON.stringify({
        jsonrpc: "2.0",
        id: 1,
        result: { tools: [{ name: "mcp_control_plane_status" }, { name: "repository_push_main" }] },
      }), "utf8"),
    }),
  }, async (base) => {
    const response = await fetch(`${base}/mcp`, {
      method: "POST",
      headers: { authorization: "Bearer opaque-test-token", "content-type": "application/json" },
      body: mcp("tools/list"),
    });
    assert.equal(response.status, 200);
    assert.equal(response.headers.get("mcp-session-id"), "opaque-session");
    assert.deepEqual((await response.json()).result.tools, [{ name: "mcp_control_plane_status" }]);
  });
});

test("blockiert nicht freigegebene Tools vor dem Broker", async () => {
  let forwarded = 0;
  await withServer({
    verifyAccessToken: async () => ({ ok: true, subject: "approved-owner", expiresAt: Math.floor(Date.now() / 1000) + 3600 }),
    forward: async () => { forwarded += 1; throw new Error("must not run"); },
  }, async (base) => {
    const response = await fetch(`${base}/mcp`, {
      method: "POST",
      headers: { authorization: "Bearer opaque-test-token", "content-type": "application/json" },
      body: mcp("tools/call", { name: "repository_push_main", arguments: {} }),
    });
    assert.equal(response.status, 403);
    assert.deepEqual(await response.json(), { error: "tool_not_allowed" });
    assert.equal(forwarded, 0);
  });
});
