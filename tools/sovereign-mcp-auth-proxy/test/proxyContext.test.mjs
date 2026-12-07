/** Expired synthetic keys/contexts only; no deployed credential or OAuth claim. */
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { chmodSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import test from "node:test";
import { canonicalMcpHeaders, CONTEXT_TTL_SECONDS, createProxyContextSigner,
  readProtectedContextKey, signProxyContext } from "../src/proxyContext.mjs";

const vector = JSON.parse(readFileSync(new URL("./fixtures/mcp_proxy_context_v1.json", import.meta.url), "utf8"));
const testKey = () => Uint8Array.from({ length: 32 }, (_, index) => index); // Deliberately public test vector.
const input = () => ({ issuer: vector.payload.iss, resource: vector.payload.aud, subject: vector.payload.sub,
  grant: structuredClone(vector.payload.grant), body: Buffer.from(vector.body), headers: { ...vector.headers } });
const clock = { nowSeconds: () => vector.payload.iat, randomId: () => vector.payload.jti };
const decode = token => JSON.parse(Buffer.from(token.split(".")[0], "base64url").toString("utf8"));

test("Node produces the exact independently generated Python v1 context bytes", () => {
  assert.equal(canonicalMcpHeaders(vector.headers), vector.canonicalHeaders);
  const result = signProxyContext(input(), testKey(), clock);
  assert.equal(result, vector.context);
  assert.equal(Buffer.from(result.split(".")[0], "base64url").toString("utf8"), vector.payloadJson);
  assert.equal(Buffer.from(result.split(".")[1], "base64url").toString("hex"), vector.signatureHex);
  assert.deepEqual(decode(result), vector.payload);
});

test("identity, grant, exact body bytes and mirrored header changes receive distinct attestations", () => {
  const original = signProxyContext(input(), testKey(), clock);
  const variants = [
    { ...input(), issuer: "https://different-issuer.example" },
    { ...input(), resource: "https://different-resource.example/mcp" },
    { ...input(), subject: "different-test-subject" },
    { ...input(), grant: { ...vector.payload.grant, tools: ["different_tool"] } },
    { ...input(), body: Buffer.from(vector.body + "\n") },
    { ...input(), headers: { ...vector.headers, "mcp-param-future": "changed" } },
  ];
  for (const changed of variants) assert.notEqual(signProxyContext(changed, testKey(), clock), original);
  const bodyChanged = decode(signProxyContext(variants[4], testKey(), clock));
  assert.equal(bodyChanged.body_sha256, createHash("sha256").update(vector.body + "\n").digest("hex"));
  assert.notEqual(bodyChanged.body_sha256, vector.payload.body_sha256);
});

test("each repeated request receives a fresh replay identifier and exactly thirty seconds of lifetime", () => {
  const nowSeconds = () => 1700000000;
  const first = decode(signProxyContext(input(), testKey(), { nowSeconds }));
  const second = decode(signProxyContext(input(), testKey(), { nowSeconds }));
  assert.notEqual(first.jti, second.jti);
  assert.match(first.jti, /^[0-9a-f]{32}$/u);
  assert.equal(first.exp - first.iat, CONTEXT_TTL_SECONDS);
  assert.equal(second.exp, first.exp);
});

test("grant identity is canonical UTF-8 order without duplicates or caller-controlled grant fields", () => {
  const changed = input();
  changed.grant.tools = ["\u{10000}", "\uE000", "é", "a", "a"];
  const result = decode(signProxyContext(changed, testKey(), clock));
  assert.deepEqual(result.grant.tools, ["a", "é", "\uE000", "\u{10000}"]);
  for (const invalid of [{ ...input().grant, extra: [] }, { tools: [] },
    { ...input().grant, tools: ["name\nwith-control"] }, { ...input().grant, tools: ["name\u0085control"] },
    { ...input().grant, tools: ["\ud800"] },
    { ...input().grant, tools: ["x".repeat(513)] }, { ...input().grant, tools: Array(513).fill("tool") }]) {
    assert.throws(() => signProxyContext({ ...input(), grant: invalid }, testKey(), clock), /CONTEXT_INVALID_GRANT/u);
  }
});

test("context inputs and final header size are bounded before any forwarding", () => {
  for (const subject of ["", "x".repeat(257), "subject\u0000other", "\ud800"]) {
    assert.throws(() => signProxyContext({ ...input(), subject }, testKey(), clock), /CONTEXT_INVALID_IDENTITY/u);
  }
  assert.throws(() => signProxyContext({ ...input(), body: Buffer.alloc(1048577) }, testKey(), clock), /CONTEXT_INVALID_BODY/u);
  assert.throws(() => signProxyContext(input(), new Uint8Array(31), clock), /CONTEXT_INVALID_KEY/u);
  assert.throws(() => signProxyContext(input(), testKey(), { ...clock, nowSeconds: () => 1.5 }), /CONTEXT_INVALID_LIFETIME/u);
  assert.throws(() => signProxyContext(input(), testKey(), { ...clock, randomId: () => "untrusted" }), /CONTEXT_INVALID_LIFETIME/u);
  const huge = input();
  huge.grant.tools = Array.from({ length: 512 }, (_, index) => `${index}-` + "x".repeat(500));
  assert.throws(() => signProxyContext(huge, testKey(), clock), /CONTEXT_TOO_LARGE/u);
});

test("header attestation ignores transport credentials and never includes caller context headers", () => {
  const headers = { ...vector.headers, authorization: "external-test-value", accept: "application/json",
    "x-sovereign-mcp-context": "caller-forged", "x-sovereign-mcp-context-extra": "caller-forged",
    "x-sovereign-mcp-private-credential": "caller-forged-private" };
  assert.equal(canonicalMcpHeaders(headers), vector.canonicalHeaders);
  assert.equal(signProxyContext({ ...input(), headers }, testKey(), clock), vector.context);
  assert.throws(() => canonicalMcpHeaders({ "Mcp-Method": "tools/list", "mcp-method": "tools/call" }), /CONTEXT_INVALID_HEADERS/u);
  assert.throws(() => canonicalMcpHeaders({ "mcp-method": ["tools/list"] }), /CONTEXT_INVALID_HEADERS/u);
});

test("signer derives identity and grants only from verified access and configured policy", () => {
  const config = { issuer: vector.payload.iss, resourceUrl: vector.payload.aud,
    allowedSubjects: new Set([vector.payload.sub]), allowedTools: new Set(vector.payload.grant.tools) };
  let keyReads = 0;
  const signer = createProxyContextSigner(config, {
    readKey: () => { keyReads += 1; return testKey(); }, ...clock,
  });
  for (const access of [undefined, { ok: false, subject: vector.payload.sub }, { ok: true, subject: "unapproved" }]) {
    assert.throws(() => signer({ access, body: Buffer.from(vector.body), headers: vector.headers }), /CONTEXT_UNVERIFIED_IDENTITY/u);
  }
  assert.equal(keyReads, 0);
  const result = signer({ access: { ok: true, subject: vector.payload.sub, expiresAt: vector.payload.iat + 60, grant: { tools: ["forged"] } },
    body: Buffer.from(vector.body), headers: vector.headers, kind: "local-control-plane" });
  assert.equal(result, vector.context);
  assert.equal(decode(result).kind, "proxy");
  assert.deepEqual(decode(result).grant.resources, []);
});

test("protected key loading accepts only the configured regular private file and strict encoding", () => {
  const directory = mkdtempSync(path.join(tmpdir(), "mcp-context-key-test-"));
  const file = path.join(directory, "synthetic-key");
  try {
    const bytes = Buffer.from(testKey());
    for (const suffix of ["", "\n"]) {
      writeFileSync(file, bytes.toString("hex") + suffix, { mode: 0o600 });
      for (const mode of [0o400, 0o440, 0o600, 0o640]) {
        chmodSync(file, mode);
        assert.deepEqual(readProtectedContextKey(file), bytes);
      }
      chmodSync(file, 0o600);
    }
    for (const mode of [0o644, 0o666, 0o660, 0o4600, 0o2640, 0o1600]) {
      chmodSync(file, mode);
      assert.throws(() => readProtectedContextKey(file), /CONTEXT_KEY_UNAVAILABLE/u);
    }
    chmodSync(file, 0o600);
    const symlink = path.join(directory, "linked-key");
    symlinkSync(file, symlink);
    assert.throws(() => readProtectedContextKey(symlink), /CONTEXT_KEY_UNAVAILABLE/u);
    assert.throws(() => readProtectedContextKey(directory), /CONTEXT_KEY_UNAVAILABLE/u);
    assert.throws(() => readProtectedContextKey("relative-key"), /CONTEXT_KEY_UNAVAILABLE/u);
    for (const invalid of [bytes.toString("hex").toUpperCase(), bytes.toString("hex") + "\n\n",
      "a".repeat(63), "a".repeat(66), Buffer.alloc(64, 0xb1)]) {
      writeFileSync(file, invalid);
      assert.throws(() => readProtectedContextKey(file), /CONTEXT_KEY_UNAVAILABLE/u);
    }
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});

test("missing key configuration remains an explicit failure, never an unsigned attestation", () => {
  const signer = createProxyContextSigner({ issuer: vector.payload.iss, resourceUrl: vector.payload.aud,
    allowedSubjects: new Set([vector.payload.sub]), allowedTools: new Set(vector.payload.grant.tools) });
  assert.throws(() => signer({ access: { ok: true, subject: vector.payload.sub, expiresAt: Math.floor(Date.now() / 1000) + 60 },
    body: Buffer.from(vector.body), headers: vector.headers }), /CONTEXT_KEY_UNAVAILABLE/u);
});

test("verified access limits context expiry and cannot sign at or after expiry", () => {
  const config = { issuer: vector.payload.iss, resourceUrl: vector.payload.aud,
    allowedSubjects: new Set([vector.payload.sub]), allowedTools: new Set(vector.payload.grant.tools) };
  const signer = createProxyContextSigner(config, { readKey: () => testKey(), ...clock });
  const request = access => ({ access, body: Buffer.from(vector.body), headers: vector.headers });
  const access = { ok: true, subject: vector.payload.sub };
  const now = vector.payload.iat;
  const short = decode(signer(request({ ...access, expiresAt: now + 5 })));
  assert.equal(short.exp, now + 5);
  assert.equal(short.iat, now);
  const long = decode(signer(request({ ...access, expiresAt: now + 60 })));
  assert.equal(long.exp, now + CONTEXT_TTL_SECONDS);
  for (const expiresAt of [now, now - 1, undefined, NaN, Infinity]) {
    assert.throws(() => signer(request({ ...access, expiresAt })), /CONTEXT_ACCESS_EXPIRED/u);
  }
});

test("expiry during signing key read is rejected at issuance", () => {
  const config = { issuer: vector.payload.iss, resourceUrl: vector.payload.aud,
    allowedSubjects: new Set([vector.payload.sub]), allowedTools: new Set(vector.payload.grant.tools) };
  let now = vector.payload.iat;
  const expiresAt = now + 1;
  const signer = createProxyContextSigner(config, {
    nowSeconds: () => now,
    randomId: clock.randomId,
    readKey: () => { now = expiresAt; return testKey(); },
  });
  assert.throws(() => signer({ access: { ok: true, subject: vector.payload.sub, expiresAt },
    body: Buffer.from(vector.body), headers: vector.headers }), /CONTEXT_ACCESS_EXPIRED/u);
});
