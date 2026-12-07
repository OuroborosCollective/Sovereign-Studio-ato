/** Request attestation after FusionAuth verification; never a second JWT issuer. */
import { createHash, createHmac, randomBytes } from "node:crypto";
import { closeSync, constants, fstatSync, openSync, readSync } from "node:fs";
import { isAbsolute } from "node:path";

export const CONTEXT_HEADER = "x-sovereign-mcp-context";
export const PRIVATE_HEADER_PREFIX = "x-sovereign-mcp-private-";
export const CONTEXT_VERSION = "sovereign.mcp.proxy-context.v1";
export const CONTEXT_TTL_SECONDS = 30;
export const MAX_CONTEXT_BYTES = 24_576;
const MAX_BODY_BYTES = 1_048_576;
const GRANT_FIELDS = ["tools", "resources", "resourceTemplates", "prompts"];
const HEADER_NAMES = new Set(["mcp-session-id", "mcp-protocol-version", "last-event-id", "mcp-method", "mcp-name"]);
const plainObject = value => value !== null && typeof value === "object" && !Array.isArray(value)
  && [Object.prototype, null].includes(Object.getPrototypeOf(value));
const digest = value => createHash("sha256").update(value).digest("hex");
const utf8Compare = (left, right) => Buffer.compare(Buffer.from(left), Buffer.from(right));

function boundedString(value, maximum, error) {
  if (typeof value !== "string" || !value || Buffer.byteLength(value, "utf8") > maximum
      || Buffer.from(value, "utf8").toString("utf8") !== value
      || /[\u0000-\u001f\u007f-\u009f]/u.test(value)) throw new Error(error);
  return value;
}

export function canonicalMcpHeaders(headers) {
  if (!plainObject(headers)) throw new Error("CONTEXT_INVALID_HEADERS");
  const pairs = [], seen = new Set();
  for (const [rawName, value] of Object.entries(headers)) {
    const name = rawName.toLowerCase();
    if (!HEADER_NAMES.has(name) && !name.startsWith("mcp-param-")) continue;
    if (!/^[\x21-\x7e]+$/u.test(name) || typeof value !== "string" || seen.has(name)
        || Buffer.from(value, "utf8").toString("utf8") !== value) throw new Error("CONTEXT_INVALID_HEADERS");
    seen.add(name);
    pairs.push([name, value]);
  }
  pairs.sort(([left], [right]) => left < right ? -1 : left > right ? 1 : 0);
  return JSON.stringify(pairs);
}

function normalizedGrant(grant) {
  if (!plainObject(grant) || Object.keys(grant).length !== GRANT_FIELDS.length
      || GRANT_FIELDS.some(field => !Object.hasOwn(grant, field))) throw new Error("CONTEXT_INVALID_GRANT");
  const result = {};
  for (const field of GRANT_FIELDS) {
    const values = grant[field];
    if (!Array.isArray(values) || values.length > 512) throw new Error("CONTEXT_INVALID_GRANT");
    result[field] = [...new Set(values.map(value => boundedString(value, 512, "CONTEXT_INVALID_GRANT")))].sort(utf8Compare);
  }
  return result;
}

export function readProtectedContextKey(path) {
  let descriptor;
  try {
    if (typeof path !== "string" || !isAbsolute(path) || !constants.O_NOFOLLOW) throw new Error("invalid_key_path");
    descriptor = openSync(path, constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK);
    const info = fstatSync(descriptor);
    const uid = typeof process.geteuid === "function" ? process.geteuid() : -1;
    if (!info.isFile() || ![0, uid].includes(info.uid) || ![0o400, 0o440, 0o600, 0o640].includes(info.mode & 0o7777)
        || info.size < 64 || info.size > 65) throw new Error("unprotected_key_file");
    const bytes = Buffer.alloc(66);
    let length = 0;
    while (length < bytes.length) {
      const read = readSync(descriptor, bytes, length, bytes.length - length, length);
      if (read === 0) break;
      length += read;
    }
    const text = bytes.subarray(0, length).toString("utf8");
    if (!/^[0-9a-f]{64}\n?$/u.test(text)) throw new Error("invalid_key_encoding");
    return Buffer.from(text.slice(0, 64), "hex");
  } catch {
    throw new Error("CONTEXT_KEY_UNAVAILABLE");
  } finally {
    if (descriptor !== undefined) closeSync(descriptor);
  }
}

export function signProxyContext({ issuer, resource, subject, grant, body, headers, expiresAt }, key, {
  nowSeconds = () => Math.floor(Date.now() / 1000),
  randomId = () => randomBytes(16).toString("hex"),
} = {}) {
  if (!(key instanceof Uint8Array) || key.byteLength !== 32) throw new Error("CONTEXT_INVALID_KEY");
  if (!(body instanceof Uint8Array) || body.byteLength > MAX_BODY_BYTES) throw new Error("CONTEXT_INVALID_BODY");
  const iat = nowSeconds(), jti = randomId();
  if (!Number.isSafeInteger(iat) || iat < 0 || !Number.isSafeInteger(iat + CONTEXT_TTL_SECONDS)
      || typeof jti !== "string" || !/^[0-9a-f]{32}$/u.test(jti)) throw new Error("CONTEXT_INVALID_LIFETIME");
  if (expiresAt !== undefined && (!Number.isSafeInteger(expiresAt) || expiresAt <= iat)) {
    throw new Error("CONTEXT_ACCESS_EXPIRED");
  }
  const exp = expiresAt === undefined ? iat + CONTEXT_TTL_SECONDS : Math.min(iat + CONTEXT_TTL_SECONDS, expiresAt);
  // Time and randomness here belong only to authentication/replay control.
  const payload = {
    v: CONTEXT_VERSION, kind: "proxy",
    iss: boundedString(issuer, 2048, "CONTEXT_INVALID_IDENTITY"),
    aud: boundedString(resource, 2048, "CONTEXT_INVALID_IDENTITY"),
    sub: boundedString(subject, 256, "CONTEXT_INVALID_IDENTITY"),
    grant: normalizedGrant(grant), iat, exp, jti,
    body_sha256: digest(body), headers_sha256: digest(canonicalMcpHeaders(headers)),
  };
  const encoded = Buffer.from(JSON.stringify(payload), "utf8").toString("base64url");
  const signature = createHmac("sha256", key).update(`${CONTEXT_VERSION}.${encoded}`, "ascii").digest("base64url");
  const result = `${encoded}.${signature}`;
  if (Buffer.byteLength(result, "ascii") > MAX_CONTEXT_BYTES) throw new Error("CONTEXT_TOO_LARGE");
  return result;
}

export function createProxyContextSigner(config, {
  readKey = readProtectedContextKey, nowSeconds = () => Math.floor(Date.now() / 1000), randomId,
} = {}) {
  return ({ access, body, headers }) => {
    if (access?.ok !== true || typeof access.subject !== "string"
        || !config.allowedSubjects.has(access.subject)) throw new Error("CONTEXT_UNVERIFIED_IDENTITY");
    if (!Number.isSafeInteger(access.expiresAt) || access.expiresAt <= nowSeconds()) {
      throw new Error("CONTEXT_ACCESS_EXPIRED");
    }
    const key = readKey(config.proxyContextKeyFile);
    return signProxyContext({ issuer: config.issuer, resource: config.resourceUrl,
      subject: access.subject, expiresAt: access.expiresAt, body, headers, grant: {
        tools: [...config.allowedTools], resources: [...(config.allowedResources ?? [])],
        resourceTemplates: [...(config.allowedResourceTemplates ?? [])], prompts: [...(config.allowedPrompts ?? [])],
      } }, key, { nowSeconds, randomId });
  };
}
