import { EncryptJWT, jwtDecrypt, jwtVerify, SignJWT } from "jose";

const MAX_BODY_BYTES = 65_536;
const CHATGPT_REDIRECT_URI = "https://chatgpt.com/connector_platform_oauth_redirect";
const DCR_AUDIENCE = "chatgpt-mcp-client";
const CALLBACK_AUDIENCE = "fusionauth-callback";

function json(response, status, payload, headers = {}) {
  response.writeHead(status, { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...headers });
  response.end(JSON.stringify(payload));
  return true;
}

function redirect(response, location) {
  response.writeHead(302, { location, "cache-control": "no-store" });
  response.end();
  return true;
}

function keyFromBase64(value, label) {
  let key;
  try {
    key = Buffer.from(value, "base64url");
  } catch {
    throw new Error(`${label} must be base64url`);
  }
  if (key.byteLength !== 32) throw new Error(`${label} must decode to exactly 32 bytes`);
  return key;
}

function exactUrl(value, label) {
  try {
    const url = new URL(value);
    if (url.protocol !== "https:") throw new Error("not https");
    return url.toString().replace(/\/$/u, "");
  } catch {
    throw new Error(`${label} must be an HTTPS URL`);
  }
}

function allowedScopes(value, requiredScope) {
  const scopes = value.split(/\s+/u).filter(Boolean);
  const supported = new Set(["openid", "profile", "email", "offline_access", requiredScope]);
  if (!scopes.includes("openid") || scopes.some((scope) => !supported.has(scope))) {
    throw new Error("only openid, profile, email and offline_access scopes are allowed");
  }
  return scopes;
}

function readText(request) {
  return new Promise((resolve, reject) => {
    let bytes = 0;
    const chunks = [];
    request.on("data", (chunk) => {
      bytes += chunk.byteLength;
      if (bytes > MAX_BODY_BYTES) {
        request.destroy();
        reject(new Error("request_too_large"));
        return;
      }
      chunks.push(chunk);
    });
    request.on("end", () => resolve(Buffer.concat(chunks).toString("utf8")));
    request.on("error", reject);
  });
}

export function createOAuthBridge(config, { fetchImpl = globalThis.fetch } = {}) {
  const bridgeIssuer = exactUrl(config.authorizationIssuer, "MCP_AUTHORIZATION_ISSUER");
  const fusionIssuer = exactUrl(config.fusionIssuer, "FUSIONAUTH_ISSUER");
  const fusionAuthorizeUrl = exactUrl(config.fusionAuthorizeUrl, "FUSIONAUTH_AUTHORIZE_URL");
  const fusionTokenUrl = exactUrl(config.fusionTokenUrl, "FUSIONAUTH_TOKEN_URL");
  const resourceUrl = exactUrl(config.resourceUrl, "MCP_RESOURCE_URL");
  const requiredScope = config.requiredScope?.trim() || "sovereign:mcp:use";
  if (!/^\S+$/u.test(requiredScope)) throw new Error("MCP_REQUIRED_SCOPE must contain one scope token");
  const bridgeCallbackUrl = `${bridgeIssuer}/oauth/fusionauth-callback`;
  const clientKey = keyFromBase64(config.clientRegistrationKey, "OAUTH_BRIDGE_CLIENT_KEY");
  const stateKey = keyFromBase64(config.stateEncryptionKey, "OAUTH_BRIDGE_STATE_KEY");
  const staticClientId = config.fusionClientId?.trim();
  if (!staticClientId) throw new Error("FUSIONAUTH_MCP_CLIENT_ID is required");

  async function register(request, response) {
    if (request.method !== "POST") return json(response, 405, { error: "method_not_allowed" }, { allow: "POST" });
    let input;
    try {
      input = JSON.parse(await readText(request));
    } catch {
      return json(response, 400, { error: "invalid_client_metadata" });
    }
    const redirectUris = Array.isArray(input?.redirect_uris) ? input.redirect_uris : [];
    if (redirectUris.length !== 1 || redirectUris[0] !== CHATGPT_REDIRECT_URI || input?.token_endpoint_auth_method !== "none") {
      return json(response, 400, { error: "invalid_client_metadata" });
    }
    const clientId = await new SignJWT({ redirect_uri: CHATGPT_REDIRECT_URI })
      .setProtectedHeader({ alg: "HS256", typ: "JWT" })
      .setIssuer(bridgeIssuer)
      .setAudience(DCR_AUDIENCE)
      .setIssuedAt()
      .setExpirationTime("30d")
      .sign(clientKey);
    return json(response, 201, {
      client_id: clientId,
      client_id_issued_at: Math.floor(Date.now() / 1000),
      redirect_uris: [CHATGPT_REDIRECT_URI],
      token_endpoint_auth_method: "none",
      grant_types: ["authorization_code", "refresh_token"],
      response_types: ["code"],
    });
  }

  async function readRegisteredClient(clientId, redirectUri) {
    const verified = await jwtVerify(clientId, clientKey, { issuer: bridgeIssuer, audience: DCR_AUDIENCE });
    if (verified.payload.redirect_uri !== CHATGPT_REDIRECT_URI || redirectUri !== CHATGPT_REDIRECT_URI) throw new Error("invalid_client");
    return verified.payload;
  }

  async function authorize(request, response, currentUrl) {
    if (request.method !== "GET") return json(response, 405, { error: "method_not_allowed" }, { allow: "GET" });
    const query = currentUrl.searchParams;
    const clientId = query.get("client_id") || "";
    const redirectUri = query.get("redirect_uri") || "";
    const codeChallenge = query.get("code_challenge") || "";
    const scope = query.get("scope") || "";
    try {
      if (query.get("response_type") !== "code" || query.get("code_challenge_method") !== "S256" || !/^[A-Za-z0-9_-]{43,128}$/u.test(codeChallenge)) {
        throw new Error("invalid_request");
      }
      if (query.get("resource") !== resourceUrl) throw new Error("invalid_target");
      await readRegisteredClient(clientId, redirectUri);
      const requestedScopes = allowedScopes(scope, requiredScope);
      const state = await new EncryptJWT({
        client_id: clientId,
        redirect_uri: redirectUri,
        original_state: query.get("state") || "",
      })
        .setProtectedHeader({ alg: "dir", enc: "A256GCM", typ: "JWT" })
        .setIssuer(bridgeIssuer)
        .setAudience(CALLBACK_AUDIENCE)
        .setIssuedAt()
        .setExpirationTime("5m")
        .encrypt(stateKey);
      const fusion = new URL(fusionAuthorizeUrl);
      fusion.searchParams.set("client_id", staticClientId);
      fusion.searchParams.set("redirect_uri", bridgeCallbackUrl);
      fusion.searchParams.set("response_type", "code");
      const fusionScopes = new Set(requestedScopes);
      fusionScopes.add("offline_access");
      fusion.searchParams.set("scope", [...fusionScopes].join(" "));
      fusion.searchParams.set("resource", resourceUrl);
      fusion.searchParams.set("code_challenge", codeChallenge);
      fusion.searchParams.set("code_challenge_method", "S256");
      fusion.searchParams.set("state", state);
      return redirect(response, fusion.toString());
    } catch {
      return json(response, 400, { error: "invalid_authorization_request" });
    }
  }

  async function fusionCallback(request, response, currentUrl) {
    if (request.method !== "GET") return json(response, 405, { error: "method_not_allowed" }, { allow: "GET" });
    const code = currentUrl.searchParams.get("code") || "";
    const encryptedState = currentUrl.searchParams.get("state") || "";
    try {
      if (currentUrl.searchParams.get("iss") !== fusionIssuer) throw new Error("invalid_callback");
      const decoded = await jwtDecrypt(encryptedState, stateKey, { issuer: bridgeIssuer, audience: CALLBACK_AUDIENCE });
      const redirectUri = decoded.payload.redirect_uri;
      const clientId = decoded.payload.client_id;
      if (typeof redirectUri !== "string" || typeof clientId !== "string") throw new Error("invalid_callback");
      await readRegisteredClient(clientId, redirectUri);
      const target = new URL(redirectUri);
      const callbackError = currentUrl.searchParams.get("error");
      if (callbackError) {
        target.searchParams.set("error", callbackError);
        for (const name of ["error_description", "error_uri"]) {
          const value = currentUrl.searchParams.get(name);
          if (value) target.searchParams.set(name, value);
        }
      } else {
        if (!code) throw new Error("invalid_callback");
        target.searchParams.set("code", code);
      }
      target.searchParams.set("iss", bridgeIssuer);
      if (typeof decoded.payload.original_state === "string" && decoded.payload.original_state) target.searchParams.set("state", decoded.payload.original_state);
      return redirect(response, target.toString());
    } catch {
      return json(response, 400, { error: "invalid_callback" });
    }
  }

  async function token(request, response) {
    if (request.method !== "POST") return json(response, 405, { error: "method_not_allowed" }, { allow: "POST" });
    let form;
    try {
      form = new URLSearchParams(await readText(request));
      const requestedGrant = form.get("grant_type");
      if (requestedGrant !== "authorization_code" && requestedGrant !== "refresh_token") return json(response, 400, { error: "unsupported_grant_type" });
      await readRegisteredClient(form.get("client_id") || "", form.get("redirect_uri") || CHATGPT_REDIRECT_URI);
      if (requestedGrant === "authorization_code") {
        if (form.get("resource") !== resourceUrl) throw new Error("invalid_target");
        if (!allowedScopes(form.get("scope") || "openid", requiredScope).includes("openid")) throw new Error("invalid_scope");
        if (!form.get("code_verifier")) throw new Error("invalid_request");
      } else {
        if (form.has("resource") && form.get("resource") !== resourceUrl) throw new Error("invalid_target");
        if (form.has("scope") && !allowedScopes(form.get("scope") || "", requiredScope).includes("openid")) throw new Error("invalid_scope");
      }
    } catch {
      return json(response, 400, { error: "invalid_request" });
    }
    const grantType = form.get("grant_type");
    const fusionForm = new URLSearchParams();
    fusionForm.set("client_id", staticClientId);
    fusionForm.set("grant_type", grantType);
    if (grantType === "authorization_code") {
      fusionForm.set("resource", resourceUrl);
      fusionForm.set("code", form.get("code") || "");
      fusionForm.set("code_verifier", form.get("code_verifier") || "");
      fusionForm.set("redirect_uri", bridgeCallbackUrl);
    } else {
      fusionForm.set("refresh_token", form.get("refresh_token") || "");
      if (form.has("scope")) fusionForm.set("scope", form.get("scope"));
    }
    try {
      const fusionResponse = await fetchImpl(fusionTokenUrl, {
        method: "POST",
        headers: { "content-type": "application/x-www-form-urlencoded", accept: "application/json" },
        body: fusionForm.toString(),
        signal: AbortSignal.timeout(15_000),
      });
      const raw = await fusionResponse.text();
      response.writeHead(fusionResponse.status, { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", pragma: "no-cache" });
      response.end(raw);
      return true;
    } catch {
      json(response, 502, { error: "authorization_upstream_unavailable" });
    }
  }

  return {
    authorizationServerMetadata: {
      issuer: bridgeIssuer,
      authorization_endpoint: `${bridgeIssuer}/oauth/authorize`,
      token_endpoint: `${bridgeIssuer}/oauth/token`,
      registration_endpoint: `${bridgeIssuer}/oauth/register`,
      token_endpoint_auth_methods_supported: ["none"],
      code_challenge_methods_supported: ["S256"],
      scopes_supported: ["openid", "profile", "email", "offline_access", requiredScope],
      grant_types_supported: ["authorization_code", "refresh_token"],
      response_types_supported: ["code"],
      authorization_response_iss_parameter_supported: true,
    },
    async handle(request, response, currentUrl) {
      if (currentUrl.pathname === "/.well-known/oauth-authorization-server") return json(response, 200, this.authorizationServerMetadata, { "access-control-allow-origin": "*" });
      if (currentUrl.pathname === "/oauth/register") return register(request, response);
      if (currentUrl.pathname === "/oauth/authorize") return authorize(request, response, currentUrl);
      if (currentUrl.pathname === "/oauth/fusionauth-callback") return fusionCallback(request, response, currentUrl);
      if (currentUrl.pathname === "/oauth/token") return token(request, response);
      return false;
    },
  };
}
