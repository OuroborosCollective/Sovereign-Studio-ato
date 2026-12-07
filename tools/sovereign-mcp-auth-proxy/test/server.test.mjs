import assert from "node:assert/strict";
import http from "node:http";
import test from "node:test";
import { createServer } from "../src/server.mjs";
import { testContextSigner } from "./support/context.mjs";

const expiresAt = Math.floor(Date.now() / 1000) + 3600;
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
    verifyAccessToken: async () => ({ ok: true, subject: "approved-owner", expiresAt }),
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
    verifyAccessToken: async () => ({ ok: true, subject: "approved-owner", expiresAt }),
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

test("revalidates access after a paused request body and never forwards a denied request", { timeout: 10000 }, async () => {
  for (const reason of ["expired", "subject_revoked"]) {
    let allowed = true, forwarded = 0;
    const first = Promise.withResolvers();
    const expiresAt = Math.floor(Date.now() / 1000) + 60;
    await withServer({
      // Explicit access-verifier boundary fixture; the HTTP server and signer are real.
      verifyAccessToken: async () => {
        const decision = allowed ? { ok: true, subject: "approved-owner", expiresAt }
          : { ok: false, reason };
        first.resolve();
        return decision;
      },
      forward: async () => { forwarded += 1; throw new Error("must not run"); },
    }, async base => {
      const body = mcp("initialize");
      const response = Promise.withResolvers();
      const request = http.request(new URL("/mcp", base), {
        method: "POST", headers: { authorization: "Bearer opaque-test-token",
          "content-type": "application/json", "content-length": Buffer.byteLength(body) },
      }, incoming => {
        const chunks = [];
        incoming.on("data", chunk => chunks.push(chunk));
        incoming.on("end", () => response.resolve({ status: incoming.statusCode,
          challenge: incoming.headers["www-authenticate"],
          body: JSON.parse(Buffer.concat(chunks).toString("utf8")) }));
        incoming.on("error", response.reject);
      });
      request.on("error", response.reject);
      request.setTimeout(4000, () => request.destroy(new Error("request timeout")));
      try {
        request.flushHeaders();
        await Promise.race([first.promise, response.promise.then(() => { throw new Error("response before first verification"); })]);
        allowed = false;
        request.end(body);
        const result = await response.promise;
        assert.equal(result.status, 401, reason);
        assert.match(result.challenge, /resource_metadata=/u);
        assert.deepEqual(result.body, { error: "unauthorized" });
        assert.equal(forwarded, 0, reason);
      } finally {
        request.destroy();
      }
    });
  }
});

test("valid access is forwarded with a context that cannot outlive its token", { timeout: 10000 }, async () => {
  let forwarded = 0;
  const expiresAt = Math.floor(Date.now() / 1000) + 20;
  await withServer({
    verifyAccessToken: async () => ({ ok: true, subject: "approved-owner", expiresAt }),
    forward: async ({ signedContext }) => {
      forwarded += 1;
      const payload = JSON.parse(Buffer.from(signedContext.split(".")[0], "base64url").toString("utf8"));
      return { upstream: new Response(null, { status: 200, headers: { "content-type": "application/json" } }),
        responseBody: Buffer.from(JSON.stringify(payload)) };
    },
  }, async base => {
    const response = await fetch(`${base}/mcp`, { method: "POST",
      headers: { authorization: "Bearer opaque-test-token", "content-type": "application/json" },
      body: mcp("initialize") });
    assert.equal(response.status, 200);
    const payload = await response.json();
    assert.equal(payload.exp, expiresAt);
    assert.ok(payload.exp > payload.iat);
    assert.equal(forwarded, 1);
  });
});

test("invalid request targets receive 400 without token verification", { timeout: 5000 }, async () => {
  let verified = 0;
  await withServer({
    verifyAccessToken: async () => { verified += 1; return { ok: false }; },
  }, async base => {
    const result = await new Promise((resolve, reject) => {
      const url = new URL(base);
      const request = http.request({ hostname: url.hostname, port: url.port,
        path: "http://[", method: "POST" }, response => {
        const chunks = [];
        response.on("data", chunk => chunks.push(chunk));
        response.on("end", () => resolve({ status: response.statusCode,
          body: Buffer.concat(chunks).toString("utf8") }));
        response.on("error", reject);
      });
      request.on("error", reject);
      request.setTimeout(1500, () => request.destroy(new Error("invalid target was not answered")));
      request.end();
    });
    assert.equal(result.status, 400);
    assert.deepEqual(JSON.parse(result.body), { error: "invalid_request_target" });
    assert.equal(verified, 0);
  });
});
