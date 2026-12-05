const port = Number.parseInt(process.env.PORT || "8080", 10);
const url = `http://127.0.0.1:${port}/.well-known/oauth-protected-resource/mcp`;

try {
  const response = await fetch(url, { signal: AbortSignal.timeout(2_000) });
  if (response.status !== 200) throw new Error(`unexpected status ${response.status}`);
  const body = await response.json();
  if (typeof body?.resource !== "string" || !Array.isArray(body?.authorization_servers)) {
    throw new Error("invalid protected-resource metadata");
  }
  process.exit(0);
} catch {
  process.exit(1);
}
