import http from "node:http";
import { createAccessVerifier, challengeHeader, parseBearerAuthorization, assertHttpsUrl } from "./auth.mjs";
import { createOAuthBridge } from "./oauthBridge.mjs";

const MAX_BODY_BYTES = 1_048_576;
const UPSTREAM_TIMEOUT_MS = 15_000;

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

function methodRequiresAllowedTool(body, allowedTools) {
  let request;
  try {
    request = JSON.parse(body.toString("utf8"));
  } catch {
    return { allowed: false, status: 400, code: "invalid_json" };
  }
  if (request?.method !== "tools/call") return { allowed: true, method: request?.method };
  const toolName = request?.params?.name;
  if (typeof toolName !== "string" || !allowedTools.has(toolName)) {
    return { allowed: false, status: 403, code: "tool_not_allowed" };
  }
  return { allowed: true, method: request.method, toolName };
}

function filterToolsFromMcpMessage(message, allowedTools) {
  if (!message?.result?.tools || !Array.isArray(message.result.tools)) return message;
  return {
    ...message,
    result: {
      ...message.result,
      tools: message.result.tools.filter((tool) => typeof tool?.name === "string" && allowedTools.has(tool.name)),
    },
  };
}

function filterToolListResponse(body, contentType, allowedTools) {
  const text = body.toString("utf8");
  if (contentType.includes("text/event-stream")) {
    return Buffer.from(text.split(/(\r?\n)/u).map((line) => {
      if (!line.startsWith("data:")) return line;
      try {
        return `data: ${JSON.stringify(filterToolsFromMcpMessage(JSON.parse(line.slice(5).trim()), allowedTools))}`;
      } catch {
        return line;
      }
    }).join(""), "utf8");
  }
  try {
    return Buffer.from(JSON.stringify(filterToolsFromMcpMessage(JSON.parse(text), allowedTools)), "utf8");
  } catch {
    return body;
  }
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

async function forwardToBroker({ body, request, config }) {
  const abort = AbortSignal.timeout(UPSTREAM_TIMEOUT_MS);
  const headers = {
    "content-type": request.headers["content-type"] || "application/json",
    "accept": request.headers.accept || "application/json, text/event-stream",
  };
  for (const header of ["mcp-session-id", "mcp-protocol-version", "last-event-id"]) {
    if (typeof request.headers[header] === "string") headers[header] = request.headers[header];
  }
  const upstream = await fetch(config.upstreamUrl, { method: request.method, headers, body, signal: abort });
  const responseBody = Buffer.from(await upstream.arrayBuffer());
  return { upstream, responseBody };
}

export function createServer(config, { verifyAccessToken, forward = forwardToBroker, oauthBridge } = {}) {
  const verify = verifyAccessToken || createAccessVerifier({
    issuer: config.issuer,
    jwksUrl: config.jwksUrl,
    audience: config.resourceUrl,
    requiredScope: config.requiredScope,
    allowedSubjects: config.allowedSubjects,
  });
  const challenge = challengeHeader(config.resourceMetadataUrl, config.requiredScope);

  return http.createServer(async (request, response) => {
    const url = new URL(request.url || "/", config.resourceUrl);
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
    if (request.method !== "POST") {
      return json(response, 405, { error: "method_not_allowed" }, { allow: "POST" });
    }

    const token = parseBearerAuthorization(request.headers.authorization);
    const access = await verify(token);
    if (!access.ok) {
      return json(response, 401, { error: "unauthorized" }, { "www-authenticate": challenge });
    }

    let body;
    try {
      body = await readBody(request);
    } catch {
      return json(response, 413, { error: "request_too_large" });
    }
    const policy = methodRequiresAllowedTool(body, config.allowedTools);
    if (!policy.allowed) {
      return json(response, policy.status, { error: policy.code });
    }

    try {
      const result = await forward({ body, request, config, subject: access.subject });
      const contentType = result.upstream.headers.get("content-type") || "application/json";
      const responseBody = policy.method === "tools/list"
        ? filterToolListResponse(result.responseBody, contentType, config.allowedTools)
        : result.responseBody;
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
  });
  const server = createServer(config, { oauthBridge });
  server.listen(config.port, config.listenHost, () => {
    console.log(`MCP auth proxy listening on ${config.listenHost}:${config.port}`);
  });
}
