import assert from "node:assert/strict";
import http from "node:http";
import test from "node:test";
import { createOAuthBridge } from "../src/oauthBridge.mjs";

const resourceUrl = "https://arelogic.space/mcp";
const bridgeIssuer = "https://arelogic.space";
const fusionIssuer = "https://fusionauth.example";
const keys = {
  clientRegistrationKey: Buffer.alloc(32, 7).toString("base64url"),
  stateEncryptionKey: Buffer.alloc(32, 9).toString("base64url"),
};

async function withBridge(run) {
  const forwardedForms = [];
  const bridge = createOAuthBridge({
    authorizationIssuer: bridgeIssuer,
    fusionIssuer,
    fusionAuthorizeUrl: `${fusionIssuer}/oauth2/authorize`,
    fusionTokenUrl: `${fusionIssuer}/oauth2/token`,
    resourceUrl,
    requiredScope: "sovereign:mcp:use",
    fusionClientId: "fusion-mcp-application-id",
    ...keys,
  }, {
    fetchImpl: async (_url, options) => {
      forwardedForms.push(new URLSearchParams(options.body));
      return new Response(JSON.stringify({ access_token: "opaque-upstream-token", token_type: "Bearer", expires_in: 300 }), {
        status: 200,
        headers: { "content-type": "application/json" },
      });
    },
  });
  const server = http.createServer(async (request, response) => {
    const handled = await bridge.handle(request, response, new URL(request.url, bridgeIssuer));
    if (!handled) {
      response.writeHead(404);
      response.end();
    }
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const { port } = server.address();
  try {
    await run(`http://127.0.0.1:${port}`, forwardedForms);
  } finally {
    await new Promise((resolve, reject) => server.close((error) => error ? reject(error) : resolve()));
  }
}

test("registriert ausschließlich den stabilen ChatGPT-Callback und vermittelt den PKCE-Codepfad", async () => {
  await withBridge(async (base, forwardedForms) => {
    const registration = await fetch(`${base}/oauth/register`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({
        redirect_uris: ["https://chatgpt.com/connector_platform_oauth_redirect"],
        token_endpoint_auth_method: "none",
      }),
    });
    assert.equal(registration.status, 201);
    const registrationPayload = await registration.json();
    assert.equal(typeof registrationPayload.client_id, "string");

    const authorize = new URL(`${base}/oauth/authorize`);
    authorize.searchParams.set("response_type", "code");
    authorize.searchParams.set("client_id", registrationPayload.client_id);
    authorize.searchParams.set("redirect_uri", "https://chatgpt.com/connector_platform_oauth_redirect");
    authorize.searchParams.set("resource", resourceUrl);
    authorize.searchParams.set("scope", "openid profile");
    authorize.searchParams.set("code_challenge", "a".repeat(43));
    authorize.searchParams.set("code_challenge_method", "S256");
    authorize.searchParams.set("state", "chatgpt-state");
    const authResponse = await fetch(authorize, { redirect: "manual" });
    assert.equal(authResponse.status, 302, await authResponse.text());
    const fusionLocation = new URL(authResponse.headers.get("location"));
    assert.equal(fusionLocation.origin, fusionIssuer);
    assert.equal(fusionLocation.pathname, "/oauth2/authorize");
    assert.equal(fusionLocation.searchParams.get("client_id"), "fusion-mcp-application-id");
    assert.equal(fusionLocation.searchParams.get("redirect_uri"), "https://arelogic.space/oauth/fusionauth-callback");
    assert.equal(fusionLocation.searchParams.get("resource"), resourceUrl);
    assert.equal(fusionLocation.searchParams.get("code_challenge_method"), "S256");
    assert.deepEqual(fusionLocation.searchParams.get("scope").split(" ").sort(), ["offline_access", "openid", "profile"]);

    const callback = new URL(`${base}/oauth/fusionauth-callback`);
    callback.searchParams.set("code", "fusionauth-one-time-code");
    callback.searchParams.set("iss", fusionIssuer);
    callback.searchParams.set("state", fusionLocation.searchParams.get("state"));
    const callbackResponse = await fetch(callback, { redirect: "manual" });
    assert.equal(callbackResponse.status, 302);
    const chatgptLocation = new URL(callbackResponse.headers.get("location"));
    assert.equal(chatgptLocation.origin, "https://chatgpt.com");
    assert.equal(chatgptLocation.searchParams.get("code"), "fusionauth-one-time-code");
    assert.equal(chatgptLocation.searchParams.get("state"), "chatgpt-state");
    assert.equal(chatgptLocation.searchParams.get("iss"), bridgeIssuer);

    const tokenResponse = await fetch(`${base}/oauth/token`, {
      method: "POST",
      headers: { "content-type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({
        grant_type: "authorization_code",
        client_id: registrationPayload.client_id,
        redirect_uri: "https://chatgpt.com/connector_platform_oauth_redirect",
        code: "fusionauth-one-time-code",
        code_verifier: "verifier-value",
        resource: resourceUrl,
      }),
    });
    assert.equal(tokenResponse.status, 200);
    assert.equal((await tokenResponse.json()).access_token, "opaque-upstream-token");
    assert.equal(forwardedForms.length, 1);
    assert.equal(forwardedForms[0].get("client_id"), "fusion-mcp-application-id");
    assert.equal(forwardedForms[0].get("redirect_uri"), "https://arelogic.space/oauth/fusionauth-callback");
    assert.equal(forwardedForms[0].get("resource"), resourceUrl);
    assert.equal(forwardedForms[0].get("code_verifier"), "verifier-value");
  });
});

test("lehnt fremde Redirect-URIs bei der Registrierung ab", async () => {
  await withBridge(async (base) => {
    const response = await fetch(`${base}/oauth/register`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ redirect_uris: ["https://attacker.example/callback"], token_endpoint_auth_method: "none" }),
    });
    assert.equal(response.status, 400);
    assert.deepEqual(await response.json(), { error: "invalid_client_metadata" });
  });
});


test("akzeptiert den ChatGPT-Refresh ohne erneut gesendete Resource- und Scope-Felder", async () => {
  await withBridge(async (base, forwardedForms) => {
    const registration = await fetch(`${base}/oauth/register`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({
        redirect_uris: ["https://chatgpt.com/connector_platform_oauth_redirect"],
        token_endpoint_auth_method: "none",
      }),
    });
    const { client_id: clientId } = await registration.json();
    const tokenResponse = await fetch(`${base}/oauth/token`, {
      method: "POST",
      headers: { "content-type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({
        grant_type: "refresh_token",
        client_id: clientId,
        refresh_token: "opaque-refresh-token",
      }),
    });
    assert.equal(tokenResponse.status, 200);
    assert.equal((await tokenResponse.json()).access_token, "opaque-upstream-token");
    assert.equal(forwardedForms.length, 1);
    assert.equal(forwardedForms[0].get("grant_type"), "refresh_token");
    assert.equal(forwardedForms[0].get("refresh_token"), "opaque-refresh-token");
    assert.equal(forwardedForms[0].get("resource"), null);
    assert.equal(forwardedForms[0].has("scope"), false);
    const restricted = await fetch(`${base}/oauth/token`, {
      method: "POST", headers: { "content-type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({ grant_type: "refresh_token", client_id: clientId,
        refresh_token: "opaque-refresh-token", scope: "openid" }),
    });
    assert.equal(restricted.status, 200);
    await restricted.json();
    assert.equal(forwardedForms[1].get("scope"), "openid");
  });
});

test("advertises and accepts the configured MCP scope and rejects unknown scopes", async () => {
  await withBridge(async base => {
    const metadata = await fetch(`${base}/.well-known/oauth-authorization-server`);
    const supported = (await metadata.json()).scopes_supported;
    assert.deepEqual(new Set(supported), new Set(["openid", "profile", "email", "offline_access", "sovereign:mcp:use"]));
    const registration = await fetch(`${base}/oauth/register`, { method: "POST",
      body: JSON.stringify({ redirect_uris: ["https://chatgpt.com/connector_platform_oauth_redirect"],
        token_endpoint_auth_method: "none" }) });
    const { client_id } = await registration.json();
    const authorize = new URL(`${base}/oauth/authorize`);
    authorize.search = new URLSearchParams({ response_type: "code", client_id,
      redirect_uri: "https://chatgpt.com/connector_platform_oauth_redirect", resource: resourceUrl,
      code_challenge: "a".repeat(43), code_challenge_method: "S256", state: "client-state",
      scope: "openid sovereign:mcp:use" });
    const accepted = await fetch(authorize, { redirect: "manual" });
    assert.equal(accepted.status, 302);
    assert.ok(new URL(accepted.headers.get("location")).searchParams.get("scope").split(" ").includes("sovereign:mcp:use"));
    authorize.searchParams.set("scope", "sovereign:mcp:use");
    assert.equal((await fetch(authorize, { redirect: "manual" })).status, 302);
    authorize.searchParams.set("scope", "openid arbitrary:admin");
    assert.equal((await fetch(authorize, { redirect: "manual" })).status, 400);
  });
});

test("valid OAuth error callbacks restore client state only at the registered redirect", async () => {
  await withBridge(async base => {
    const registration = await fetch(`${base}/oauth/register`, { method: "POST",
      body: JSON.stringify({ redirect_uris: ["https://chatgpt.com/connector_platform_oauth_redirect"],
        token_endpoint_auth_method: "none" }) });
    const { client_id } = await registration.json();
    const authorize = new URL(`${base}/oauth/authorize`);
    authorize.search = new URLSearchParams({ response_type: "code", client_id,
      redirect_uri: "https://chatgpt.com/connector_platform_oauth_redirect", resource: resourceUrl,
      code_challenge: "a".repeat(43), code_challenge_method: "S256", scope: "openid", state: "client-state" });
    const auth = await fetch(authorize, { redirect: "manual" });
    assert.equal(auth.status, 302);
    const encryptedState = new URL(auth.headers.get("location")).searchParams.get("state");
    const callback = new URL(`${base}/oauth/fusionauth-callback`);
    callback.search = new URLSearchParams({ error: "access_denied", iss: fusionIssuer, state: encryptedState });
    const accepted = await fetch(callback, { redirect: "manual" });
    assert.equal(accepted.status, 302);
    const target = new URL(accepted.headers.get("location"));
    assert.equal(target.origin + target.pathname, "https://chatgpt.com/connector_platform_oauth_redirect");
    assert.equal(target.searchParams.get("error"), "access_denied");
    assert.equal(target.searchParams.get("state"), "client-state");
    assert.equal(target.searchParams.get("iss"), bridgeIssuer);
    assert.equal(target.searchParams.has("code"), false);
    for (const [field, value] of [["state", "invalid"], ["iss", "https://wrong.example"], ["code", "ambiguous"]]) {
      const bad = new URL(callback);
      bad.searchParams.set(field, value);
      const rejected = await fetch(bad, { redirect: "manual" });
      assert.equal(rejected.status, 400);
      assert.equal(rejected.headers.get("location"), null);
    }
  });
});
