/** Real loopback HTTP and key files; the upstream is an explicit test double. */
import assert from "node:assert/strict";
import { createHash, createHmac, randomBytes } from "node:crypto";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import http from "node:http";
import { tmpdir } from "node:os";
import path from "node:path";
import test from "node:test";
import { HEALTH_ISSUER, HEALTH_SUBJECT, loadProbeConfig, probeUpstream } from "../src/probeUpstream.mjs";
import { canonicalMcpHeaders, CONTEXT_HEADER, CONTEXT_VERSION } from "../src/proxyContext.mjs";

const initialize = () => ({ jsonrpc: "2.0", id: 1, result: { protocolVersion: "2025-11-25",
  serverInfo: { name: "Sovereign ChatGPT Operator" }, capabilities: {} } });

async function withUpstream(reply, run) {
  const directory = mkdtempSync(path.join(tmpdir(), "mcp-health-probe-test-"));
  const syntheticKey = randomBytes(32), keyFile = path.join(directory, "synthetic-key");
  writeFileSync(keyFile, syntheticKey.toString("hex"), { mode: 0o600 });
  const requests = [];
  const upstream = http.createServer(async (request, response) => {
    const chunks = [];
    for await (const chunk of request) chunks.push(chunk);
    requests.push({ headers: request.headers, body: Buffer.concat(chunks) });
    const result = await reply(requests.at(-1));
    response.writeHead(result.status ?? 200, { "content-type": "application/json", ...result.headers });
    response.end(typeof result.body === "string" ? result.body : JSON.stringify(result.body));
  });
  await new Promise(resolve => upstream.listen(0, "127.0.0.1", resolve));
  try {
    await run({ resourceUrl: "https://test-resource.invalid/mcp",
      upstreamUrl: `http://127.0.0.1:${upstream.address().port}/mcp`, keyFile }, requests, syntheticKey);
  } finally {
    upstream.closeAllConnections();
    await new Promise(resolve => upstream.close(resolve));
    rmSync(directory, { recursive: true, force: true });
  }
}

test("the probe signs its fixed service identity and empty grant, and stops when tools are not advertised", async () => {
  await withUpstream(() => ({ body: initialize() }), async (config, requests, syntheticKey) => {
    assert.deepEqual(await probeUpstream(config), { ok: true, protocol_version: "2025-11-25",
      server_name: "Sovereign ChatGPT Operator" });
    assert.equal(requests.length, 1);
    const observed = requests[0], request = JSON.parse(observed.body);
    assert.equal(request.method, "initialize");
    assert.equal(request.params.protocolVersion, "2025-11-25");
    const [encoded, signature] = observed.headers[CONTEXT_HEADER].split(".");
    assert.equal(signature, createHmac("sha256", syntheticKey)
      .update(`${CONTEXT_VERSION}.${encoded}`, "ascii").digest("base64url"));
    const payload = JSON.parse(Buffer.from(encoded, "base64url"));
    assert.deepEqual([payload.kind, payload.iss, payload.sub, payload.aud],
      ["proxy", HEALTH_ISSUER, HEALTH_SUBJECT, config.resourceUrl]);
    assert.deepEqual(payload.grant, { tools: [], resources: [], resourceTemplates: [], prompts: [] });
    assert.equal(payload.body_sha256, createHash("sha256").update(observed.body).digest("hex"));
    assert.equal(payload.headers_sha256, createHash("sha256").update(canonicalMcpHeaders(observed.headers)).digest("hex"));
    assert.equal(observed.headers.authorization, undefined);
    assert.equal(observed.headers["x-sovereign-mcp-private-credential"], undefined);
  });
});

test("probe rejects wrong protocol identity, malformed replies, errors and redirect destinations", async () => {
  const wrongVersion = initialize(); wrongVersion.result.protocolVersion = "invented";
  const wrongServer = initialize(); wrongServer.result.serverInfo.name = "unrelated test double";
  const ownerCapabilities = initialize(); ownerCapabilities.result.capabilities.resources = {};
  const ownerInstructions = initialize(); ownerInstructions.result.instructions = "private owner instructions";
  for (const body of [wrongVersion, wrongServer, {}, { ...initialize(), id: 2 },
    { ...initialize(), error: { code: -1 } }, { ...initialize(), method: "initialize" },
    ownerCapabilities, ownerInstructions, "malformed"]) {
    await withUpstream(() => ({ body }), async config => {
      await assert.rejects(probeUpstream(config), /proxy_upstream_probe_failed/u);
    });
  }
  await withUpstream(() => ({ body: initialize() }), async (destination, redirectedRequests) => {
    await withUpstream(() => ({ status: 307, headers: { location: destination.upstreamUrl }, body: "" }), async config => {
      await assert.rejects(probeUpstream(config), /proxy_upstream_probe_failed/u);
    });
    assert.equal(redirectedRequests.length, 0);
  });
});

test("probe cannot contact upstream without its protected key and bounds reply bytes", async () => {
  await withUpstream(() => ({ body: "x".repeat(65_537) }), async (config, requests) => {
    await assert.rejects(probeUpstream({ ...config, keyFile: undefined }), /proxy_upstream_probe_failed/u);
    assert.equal(requests.length, 0);
    await assert.rejects(probeUpstream(config), /proxy_upstream_probe_failed/u);
    assert.equal(requests.length, 1);
  });
});

test("probe configuration accepts only the configured canonical resource and upstream route", () => {
  const environment = { MCP_RESOURCE_URL: "https://test-resource.invalid/mcp", MCP_UPSTREAM_URL: "http://upstream.invalid:8090/mcp",
    MCP_PROXY_CONTEXT_KEY_FILE: "/run/secrets/synthetic-test-key" };
  assert.deepEqual(loadProbeConfig(environment), { resourceUrl: environment.MCP_RESOURCE_URL,
    upstreamUrl: environment.MCP_UPSTREAM_URL, keyFile: environment.MCP_PROXY_CONTEXT_KEY_FILE });
  for (const change of [{ MCP_RESOURCE_URL: "http://insecure.invalid/mcp" },
    { MCP_UPSTREAM_URL: "https://upstream.invalid/mcp?other=route" }, { MCP_UPSTREAM_URL: "file:///mcp" },
    { MCP_UPSTREAM_URL: "http://user:credential@upstream.invalid/mcp" }, { MCP_RESOURCE_URL: "https://resource.invalid/other" }]) {
    assert.throws(() => loadProbeConfig({ ...environment, ...change }), /proxy_upstream_probe_failed/u);
  }
});

test("tools capability declaration requires a complete, empty catalog", async () => {
  for (const [catalog, error, accepted] of [
    [{ tools: [] }, undefined, true],
    [{ tools: [{ name: "private_tool" }] }],
    [{ tools: [], nextCursor: "another-page" }],
    [{ tools: [], resultType: "partial" }],
    [{ tools: [] }, { code: -32603, message: "upstream error" }],
  ]) {
    await withUpstream(observed => {
      const request = JSON.parse(observed.body);
      if (request.method === "initialize") {
        const body = initialize(); body.result.capabilities.tools = {};
        return { body };
      }
      assert.equal(request.method, "tools/list");
      return { body: { jsonrpc: "2.0", id: request.id, result: catalog, ...(error && { error }) } };
    }, async (config, requests, syntheticKey) => {
      if (!accepted) await assert.rejects(probeUpstream(config), /proxy_upstream_probe_failed/u);
      else assert.equal((await probeUpstream(config)).ok, true);
      assert.equal(requests.length, 2);
      const [encoded, signature] = requests[1].headers[CONTEXT_HEADER].split(".");
      assert.equal(signature, createHmac("sha256", syntheticKey)
        .update(`${CONTEXT_VERSION}.${encoded}`, "ascii").digest("base64url"));
      const payload = JSON.parse(Buffer.from(encoded, "base64url"));
      assert.deepEqual(payload.grant, { tools: [], resources: [], resourceTemplates: [], prompts: [] });
      assert.equal(payload.sub, HEALTH_SUBJECT);
      assert.equal(payload.body_sha256, createHash("sha256").update(requests[1].body).digest("hex"));
      assert.equal(payload.headers_sha256, createHash("sha256").update(canonicalMcpHeaders(requests[1].headers)).digest("hex"));
    });
  }
});
