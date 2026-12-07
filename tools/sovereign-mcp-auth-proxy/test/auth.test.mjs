import assert from "node:assert/strict";
import http from "node:http";
import test from "node:test";
import { decodeJwt, exportJWK, generateKeyPair, SignJWT } from "jose";
import { createAccessVerifier, parseBearerAuthorization } from "../src/auth.mjs";

const issuer = "https://issuer.example";
const audience = "https://arelogic.space/mcp";

async function withJwks(run) {
  const { privateKey, publicKey } = await generateKeyPair("RS256");
  const jwk = await exportJWK(publicKey);
  jwk.kid = "test-key";
  jwk.alg = "RS256";
  const server = http.createServer((request, response) => {
    assert.equal(request.url, "/.well-known/jwks.json");
    response.writeHead(200, { "content-type": "application/json" });
    response.end(JSON.stringify({ keys: [jwk] }));
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const { port } = server.address();
  const jwksUrl = `https://issuer.example/.well-known/jwks.json`;
  const fetchImpl = globalThis.fetch;
  const originalFetch = globalThis.fetch;
  globalThis.fetch = (input, init) => {
    const url = typeof input === "string" ? input : input.url;
    if (url === jwksUrl) return fetchImpl(`http://127.0.0.1:${port}/.well-known/jwks.json`, init);
    return fetchImpl(input, init);
  };
  try {
    await run(privateKey, jwksUrl);
  } finally {
    globalThis.fetch = originalFetch;
    await new Promise((resolve, reject) => server.close((error) => error ? reject(error) : resolve()));
  }
}

async function issue(privateKey, claims = {}) {
  const now = Math.floor(Date.now() / 1000);
  const { sub = "approved-owner", ...remainingClaims } = claims;
  return new SignJWT({ scope: "sovereign:mcp:use", ...remainingClaims })
    .setProtectedHeader({ alg: "RS256", kid: "test-key" })
    .setIssuer(issuer)
    .setAudience(audience)
    .setSubject(sub)
    .setIssuedAt(now)
    .setExpirationTime(now + 60)
    .sign(privateKey);
}

test("akzeptiert ausschließlich signierte Tokens mit exaktem Owner, Audience und Scope", async () => {
  await withJwks(async (privateKey, jwksUrl) => {
    const verify = createAccessVerifier({
      issuer,
      jwksUrl,
      audience,
      requiredScope: "sovereign:mcp:use",
      allowedSubjects: new Set(["approved-owner"]),
    });
    const valid = await issue(privateKey);
    assert.deepEqual(await verify(valid), { ok: true, subject: "approved-owner", expiresAt: decodeJwt(valid).exp });
    assert.deepEqual(await verify(await issue(privateKey, { scope: "openid profile" })), { ok: false, reason: "scope_missing" });
    assert.deepEqual(await verify(await issue(privateKey, { sub: "different-owner" })), { ok: false, reason: "subject_not_allowed" });
    assert.deepEqual(await verify("not-a-jwt"), { ok: false, reason: "missing_or_malformed" });
  });
});

test("akzeptiert nur einen syntaktisch eindeutigen Bearer-Header", () => {
  assert.equal(parseBearerAuthorization("Bearer one.two_three-~"), "one.two_three-~");
  assert.equal(parseBearerAuthorization("bearer one.Two"), "one.Two");
  assert.equal(parseBearerAuthorization("bEaReR one.Two_three-~"), "one.Two_three-~");
  assert.equal(parseBearerAuthorization("Bearer one.two, Bearer three.four"), null);
  assert.equal(parseBearerAuthorization("Bearer one.two three.four"), null);
  assert.equal(parseBearerAuthorization("Basic value"), null);
  assert.equal(parseBearerAuthorization(undefined), null);
});

test("verwirft fremde Audience, Issuer, Signatur und abgelaufene echte Test-JWTs", async () => {
  await withJwks(async (privateKey, jwksUrl) => {
    const verify = createAccessVerifier({ issuer, jwksUrl, audience,
      requiredScope: "sovereign:mcp:use", allowedSubjects: new Set(["approved-owner"]) });
    const { privateKey: unrelatedKey } = await generateKeyPair("RS256");
    const now = Math.floor(Date.now() / 1000);
    for (const mismatch of [{ audience: "https://different-resource.example/mcp" },
      { issuer: "https://different-issuer.example" }, { key: unrelatedKey }, { expiration: now - 60 }]) {
      const signed = await new SignJWT({ scope: "sovereign:mcp:use" })
        .setProtectedHeader({ alg: "RS256", kid: "test-key" })
        .setIssuer(mismatch.issuer ?? issuer).setAudience(mismatch.audience ?? audience)
        .setSubject("approved-owner").setIssuedAt(now - 120)
        .setExpirationTime(mismatch.expiration ?? now + 60).sign(mismatch.key ?? privateKey);
      assert.deepEqual(await verify(signed), { ok: false, reason: "verification_failed" });
    }
  });
});

test("retains the verified expiry and rejects JWTs without an expiry", async () => {
  await withJwks(async (privateKey, jwksUrl) => {
    const verify = createAccessVerifier({ issuer, jwksUrl, audience,
      requiredScope: "sovereign:mcp:use", allowedSubjects: new Set(["approved-owner"]) });
    const expiresAt = Math.floor(Date.now() / 1000) + 60;
    const token = () => new SignJWT({ scope: "sovereign:mcp:use" })
      .setProtectedHeader({ alg: "RS256", kid: "test-key" })
      .setIssuer(issuer).setAudience(audience).setSubject("approved-owner");
    const verified = await verify(await token().setExpirationTime(expiresAt).sign(privateKey));
    assert.deepEqual(verified, { ok: true, subject: "approved-owner", expiresAt });
    assert.equal((await verify(await token().sign(privateKey))).ok, false);
  });
});
