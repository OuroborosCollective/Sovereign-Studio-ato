import { createRemoteJWKSet, jwtVerify } from "jose";

export function assertHttpsUrl(value, label) {
  let url;
  try {
    url = new URL(value);
  } catch {
    throw new Error(`${label} must be a valid URL`);
  }
  if (url.protocol !== "https:") {
    throw new Error(`${label} must use HTTPS`);
  }
  return url;
}

export function challengeHeader(resourceMetadataUrl, requiredScope) {
  return `Bearer resource_metadata="${resourceMetadataUrl}", scope="${requiredScope}"`;
}

function scopesFromClaim(scope) {
  if (typeof scope !== "string") return new Set();
  return new Set(scope.split(/\s+/u).filter(Boolean));
}

function audienceContains(audience, expectedAudience) {
  if (typeof audience === "string") return audience === expectedAudience;
  return Array.isArray(audience) && audience.includes(expectedAudience);
}

export function createAccessVerifier({ issuer, jwksUrl, audience, requiredScope, allowedSubjects }) {
  const trustedIssuer = assertHttpsUrl(issuer, "OAUTH_ISSUER").toString().replace(/\/$/u, "");
  const trustedJwksUrl = assertHttpsUrl(jwksUrl, "OAUTH_JWKS_URL");
  const trustedAudience = assertHttpsUrl(audience, "MCP_RESOURCE_URL").toString().replace(/\/$/u, "");
  if (!requiredScope || /\s/u.test(requiredScope)) {
    throw new Error("MCP_REQUIRED_SCOPE must be one non-empty scope token");
  }
  if (!(allowedSubjects instanceof Set) || allowedSubjects.size === 0) {
    throw new Error("MCP_ALLOWED_SUBJECTS must contain at least one approved subject");
  }

  const remoteJwks = createRemoteJWKSet(trustedJwksUrl);

  return async function verifyAccessToken(rawToken) {
    if (typeof rawToken !== "string" || rawToken.length < 16) {
      return { ok: false, reason: "missing_or_malformed" };
    }

    try {
      const { payload } = await jwtVerify(rawToken, remoteJwks, {
        issuer: trustedIssuer,
        audience: trustedAudience,
      });
      const subject = typeof payload.sub === "string" ? payload.sub : "";
      if (!subject || !allowedSubjects.has(subject)) {
        return { ok: false, reason: "subject_not_allowed" };
      }
      if (!audienceContains(payload.aud, trustedAudience)) {
        return { ok: false, reason: "audience_mismatch" };
      }
      if (!scopesFromClaim(payload.scope).has(requiredScope)) {
        return { ok: false, reason: "scope_missing" };
      }
      const expiresAt = Math.floor(payload.exp);
      if (typeof payload.exp !== "number" || !Number.isSafeInteger(expiresAt)
          || expiresAt <= Math.floor(Date.now() / 1000)) {
        return { ok: false, reason: "verification_failed" };
      }
      return { ok: true, subject, expiresAt };
    } catch {
      return { ok: false, reason: "verification_failed" };
    }
  };
}

export function parseBearerAuthorization(header) {
  if (typeof header !== "string") return null;
  const match = /^Bearer ([A-Za-z0-9._~-]+)$/iu.exec(header.trim());
  return match ? match[1] : null;
}
