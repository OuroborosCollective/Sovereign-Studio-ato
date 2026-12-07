import http from "node:http";
import { createAccessVerifier, challengeHeader, parseBearerAuthorization, assertHttpsUrl } from "./auth.mjs";
import { createOAuthBridge } from "./oauthBridge.mjs";
import { filterToolListResponse, isAllowedOrigin, methodRequiresAllowedTool,
  readBoundedUpstreamBody, upstreamHeaders, upstreamTimeoutMs } from "./mcpBoundary.mjs";
import { CONTEXT_HEADER, PRIVATE_HEADER_PREFIX, createProxyContextSigner } from "./proxyContext.mjs";

const MAX_BODY_BYTES = 1_048_576;
const MAX_UPSTREAM_BODY_BYTES = 2_097_152;

function env(name) {
  const value = process.env[name]?.trim();
  if (!value) throw new Error(`${name} is required`);
  return value;
}

function csvSet(name) {
  const values = env(name).split(",").map((value) => value.trim()).filter(Boolean);
  if (values.length === 0 || values.includes("*")) {
    throw new Error(`${name} must contain explicit values and must not include *`);
  }
  return new Set(values);
}

export function loadConfig(environment = process.env) {
  const get = (name) => {
    const value = environment[name]?.trim();
    if (!value) throw new Error(`${name} is required`);
    return value;
  };
  const resourceUrl = assertHttpsUrl(get("MCP_RESOURCE_URL"), "MCP_RESOURCE_URL").toString().replace(/\/$/u, "");
  const issuer = assertHttpsUrl(get("FUSIONAUTH_ISSUER"), "FUSIONAUTH_ISSUER").toString().replace(/\/$/u, "");
  const jwksUrl = assertHttpsUrl(get("FUSIONAUTH_JWKS_URL"), "FUSIONAUTH_JWKS_URL").toString();
  const authorizationIssuer = assertHttpsUrl(get("MCP_AUTHORIZATION_ISSUER"), "MCP_AUTHORIZATION_ISSUER").toString().replace(/\/$/u, "");
  const fusionAuthorizeUrl = assertHttpsUrl(get("FUSIONAUTH_AUTHORIZE_URL"), "FUSIONAUTH_AUTHORIZE_URL").toString();
  const fusionTokenUrl = assertHttpsUrl(get("FUSIONAUTH_TOKEN_URL"), "FUSIONAUTH_TOKEN_URL").toString();
  const upstreamUrl = new URL(get("MCP_UPSTREAM_URL"));
  if (upstreamUrl.protocol !== "http:" && upstreamUrl.protocol !== "https:") {
    throw new Error("MCP_UPSTREAM_URL must use HTTP or HTTPS");
  }
  const parseCsv = (name) => {
    const values = get(name).split(",").map((value) => value.trim()).filter(Boolean);
    if (values.length === 0 || values.includes("*")) {
      throw new Error(`${name} must contain explicit values and must not include *`);
    }
    return new Set(values);
  };
  const requiredScope = get("MCP_REQUIRED_SCOPE");
  if (/\s/u.test(requiredScope)) throw new Error("MCP_REQUIRED_SCOPE must contain one scope token");
  const optionalGrant = name => environment[name]?.trim() ? parseCsv(name) : new Set();
  const allowedOrigins = environment.MCP_ALLOWED_ORIGINS === undefined
    ? new Set([new URL(resourceUrl).origin]) : parseCsv("MCP_ALLOWED_ORIGINS");
  for (const origin of allowedOrigins) {
    if (!isAllowedOrigin(origin, allowedOrigins)) throw new Error("MCP_ALLOWED_ORIGINS must contain exact HTTPS origins");
  }
  return {
    listenHost: environment.LISTEN_HOST?.trim() || "0.0.0.0",
    port: Number.parseInt(environment.PORT || "8080", 10),
    resourceUrl,
    resourceMetadataUrl: `${resourceUrl.replace(/\/mcp$/u, "")}/.well-known/oauth-protected-resource/mcp`,
    issuer,
    jwksUrl,
    authorizationIssuer,
    fusionAuthorizeUrl,
    fusionTokenUrl,
    fusionClientId: get("FUSIONAUTH_MCP_CLIENT_ID"),
    clientRegistrationKey: get("OAUTH_BRIDGE_CLIENT_KEY"),
    stateEncryptionKey: get("OAUTH_BRIDGE_STATE_KEY"),
    upstreamUrl: upstreamUrl.toString(),
    requiredScope,
    allowedSubjects: parseCsv("MCP_ALLOWED_SUBJECTS"),
    allowedTools: parseCsv("MCP_ALLOWED_TOOLS"),
    allowedResources: optionalGrant("MCP_ALLOWED_RESOURCES"),
    allowedResourceTemplates: optionalGrant("MCP_ALLOWED_RESOURCE_TEMPLATES"),
    allowedPrompts: optionalGrant("MCP_ALLOWED_PROMPTS"),
    allowedOrigins,
    proxyContextKeyFile: environment.MCP_PROXY_CONTEXT_KEY_FILE?.trim() || "",
  };
}

function json(response, status, payload, headers = {}) {
  response.writeHead(status, { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...headers });
  response.end(JSON.stringify(payload));
}

function readBody(request) {
  return new Promise((resolve, reject) => {
    let size = 0;
    const chunks = [];
    request.on("data", (chunk) => {
      size += chunk.length;
      if (size > MAX_BODY_BYTES) {
        reject(new Error("body_too_large"));
        request.destroy();
        return;
      }
      chunks.push(chunk);
    });
    request.on("end", () => resolve(Buffer.concat(chunks)));
    request.on("error", reject);
  });
}

function safeResponseHeaders(upstream) {
  const allowed = ["content-type", "mcp-session-id", "mcp-protocol-version"];
  const result = { "cache-control": "no-store" };
  for (const header of allowed) {
    const value = upstream.headers.get(header);
    if (value) result[header] = value;
  }
  return result;
}

async function forwardToBroker({ body, request, config, policy, forwardedHeaders, signedContext }) {
  // This bounds HTTP waiting, not the host broker's independently bounded work.
  // An HTTP abort must never be reported as proof of host/container cleanup.
  const abort = AbortSignal.timeout(upstreamTimeoutMs(policy));
  if (typeof signedContext !== "string" || !signedContext) throw new Error("proxy_context_unavailable");
  const headers = { ...forwardedHeaders };
  for (const name of Object.keys(headers)) {
    const lower = name.toLowerCase();
    if (lower.startsWith(CONTEXT_HEADER) || lower.startsWith(PRIVATE_HEADER_PREFIX)) delete headers[name];
  }
  headers[CONTEXT_HEADER] = signedContext;
  const upstream = await fetch(config.upstreamUrl, {
    method: request.method, headers, body, signal: abort, redirect: "manual",
  });
  const responseBody = await readBoundedUpstreamBody(upstream, MAX_UPSTREAM_BODY_BYTES);
  return { upstream, responseBody };
}

export function createServer(config, { verifyAccessToken, forward = forwardToBroker, oauthBridge, proxyContextSigner } = {}) {
  const verify = verifyAccessToken || createAccessVerifier({
    issuer: config.issuer,
    jwksUrl: config.jwksUrl,
    audience: config.resourceUrl,
    requiredScope: config.requiredScope,
    allowedSubjects: config.allowedSubjects,
  });
  const challenge = challengeHeader(config.resourceMetadataUrl, config.requiredScope);
  const allowedOrigins = config.allowedOrigins ?? new Set([new URL(config.resourceUrl).origin]);
  const signContext = proxyContextSigner ?? createProxyContextSigner(config);

  return http.createServer(async (request, response) => {
    let url;
    try {
      url = new URL(request.url || "/", config.resourceUrl);
    } catch {
      return json(response, 400, { error: "invalid_request_target" });
    }
    const isOAuthRoute = url.pathname === "/.well-known/oauth-authorization-server"
      || url.pathname === "/oauth/register"
      || url.pathname === "/oauth/authorize"
      || url.pathname === "/oauth/fusionauth-callback"
      || url.pathname === "/oauth/token";
    if (oauthBridge && isOAuthRoute) {
      await oauthBridge.handle(request, response, url);
      return;
    }
    if (request.method === "GET" && url.pathname === "/.well-known/oauth-protected-resource/mcp") {
      return json(response, 200, {
        resource: config.resourceUrl,
        authorization_servers: [config.authorizationIssuer],
        scopes_supported: [config.requiredScope],
      }, { "access-control-allow-origin": "*" });
    }
    if (url.pathname !== "/mcp") return json(response, 404, { error: "not_found" });
    if (!isAllowedOrigin(request.headers.origin, allowedOrigins)) {
      return json(response, 403, { error: "origin_not_allowed" });
    }
    if (request.method !== "POST") {
      return json(response, 405, { error: "method_not_allowed" }, { allow: "POST" });
    }

    const token = parseBearerAuthorization(request.headers.authorization);
    const unauthorized = () => json(response, 401, { error: "unauthorized" }, { "www-authenticate": challenge });
    const access = await verify(token);
    if (!access.ok || !Number.isSafeInteger(access.expiresAt)
        || access.expiresAt <= Math.floor(Date.now() / 1000)) {
      return unauthorized();
    }
    // The existing private tunnel has its own server-held credential and grant.
    // Public OAuth callers cannot carry that distinct admission into this path.
    if (Object.keys(request.headers).some(name => name.toLowerCase().startsWith(PRIVATE_HEADER_PREFIX))) {
      return json(response, 403, { error: "private_credential_not_allowed" });
    }

    let body;
    try {
      body = await readBody(request);
    } catch {
      return json(response, 413, { error: "request_too_large" });
    }
    const policy = methodRequiresAllowedTool(body, config.allowedTools, request.headers);
    if (!policy.allowed) {
      if (policy.rpcCode) {
        return json(response, policy.status, { jsonrpc: "2.0", id: policy.requestId ?? null,
          error: { code: policy.rpcCode, message: "MCP request headers do not match the request body" } });
      }
      return json(response, policy.status, { error: policy.code });
    }

    const forwardedHeaders = upstreamHeaders(request.headers);
    // Body intake can outlast the original authorization decision.
    const refreshed = await verify(token);
    if (!refreshed.ok || refreshed.subject !== access.subject || refreshed.expiresAt !== access.expiresAt
        || !config.allowedSubjects.has(refreshed.subject) || refreshed.expiresAt <= Math.floor(Date.now() / 1000)) {
      return unauthorized();
    }
    let signedContext;
    try {
      signedContext = signContext({ access: refreshed, body, headers: forwardedHeaders });
      if (typeof signedContext !== "string" || !signedContext) throw new Error("invalid_proxy_context");
    } catch (error) {
      if (error?.message === "CONTEXT_ACCESS_EXPIRED" || error?.message === "CONTEXT_UNVERIFIED_IDENTITY") {
        return unauthorized();
      }
      return json(response, 503, { error: "proxy_context_unavailable" });
    }

    try {
      const result = await forward({ body, request, config, subject: refreshed.subject, policy,
        forwardedHeaders, signedContext });
      const contentType = result.upstream.headers.get("content-type") || "application/json";
      let responseBody = result.responseBody;
      if (policy.method === "tools/list") {
        const rejected = result.upstream.status < 200 || result.upstream.status >= 300;
        try {
          responseBody = filterToolListResponse(responseBody, contentType, config.allowedTools,
            policy.requestId, { errorsOnly: rejected });
        } catch (error) {
          if (!rejected) throw error;
          // Legacy version rejection and HTTP authorization failures remain
          // failures with their original status, without disclosing raw bodies.
          return json(response, result.upstream.status, { error: "upstream_request_rejected" }, {
            ...safeResponseHeaders(result.upstream), "content-type": "application/json; charset=utf-8",
          });
        }
      }
      response.writeHead(result.upstream.status, safeResponseHeaders(result.upstream));
      response.end(responseBody);
    } catch {
      json(response, 502, { error: "upstream_unavailable" });
    }
  });
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const config = loadConfig();
  const oauthBridge = createOAuthBridge({
    authorizationIssuer: config.authorizationIssuer,
    fusionIssuer: config.issuer,
    fusionAuthorizeUrl: config.fusionAuthorizeUrl,
    fusionTokenUrl: config.fusionTokenUrl,
    resourceUrl: config.resourceUrl,
    fusionClientId: config.fusionClientId,
    clientRegistrationKey: config.clientRegistrationKey,
    stateEncryptionKey: config.stateEncryptionKey,
    requiredScope: config.requiredScope,
  });
  const server = createServer(config, { oauthBridge });
  server.listen(config.port, config.listenHost, () => {
    console.log(`MCP auth proxy listening on ${config.listenHost}:${config.port}`);
  });
}
