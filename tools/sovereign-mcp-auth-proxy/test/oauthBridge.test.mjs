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
  });
});
