# Existing Sovereign MCP OAuth proxy

This directory versions the OAuth proxy already installed at
`/opt/sovereign-chatgpt-tools/mcp-auth-proxy`. It is part of the existing
Sovereign public MCP resource and Unix host-broker path. The canonical Unity
Director and its game authority remain in the independent ARPG repository.

## Ownership and provenance

The host checkout had no Git metadata and its image had no OCI source/revision
labels. `SOURCE_CAPTURE.json` records the original file hashes and exact
baseline commit. An independent Docker archive readback verified that the six
application/package files in the running, unmounted image match the captured
host bytes. Credentials and `proxy.env` are excluded from source and image
build context.

The OAuth bridge retains its captured source bytes. The FusionAuth verifier retains
its existing trust boundaries and now requires and carries the verified token expiry.
The MCP boundary adds modern mirrored-header validation and forwarding, explicit
Origin validation, single-request admission and fail-closed JSON/SSE tool-list
filtering. Tool filtering preserves opaque cursors and modern result metadata,
including an empty permitted page with a continuation. A missing or malformed
protected list never passes through as unfiltered data.

The four Ashen operations use bounded upstream HTTP budgets matching their
existing broker RPC bounds plus a margin. All other methods retain the existing
15-second budget. Aborting HTTP is not proof that host work was cancelled;
the broker and ARPG bridge separately own process and container cleanup.

## Verification

The `Sovereign MCP Auth Proxy` workflow builds the exact PR head with an
immutable Node base and frozen package lock. It independently copies actual
image source files and compares them before execution. The same HTTP regression
file is first run against the captured original server bytes to preserve a
causal failing baseline, then the complete candidate suite must pass.

CI reads the baseline from capture squash commit `04f066bca58480463aca76e60d3d28308548a7f1`,
which is retained in `main` history and contains the same proxy tree as the
original capture commit recorded in `SOURCE_CAPTURE.json`. Keep this commit in
`main` history. Future squash or rebase merges retain it as an ancestor of
`main`, even when the original capture branch is deleted. CI checks the
captured server's SHA-256 before running the regressions.

The authentication and upstream services in these tests are explicitly test
fixtures. The workflow preserves original failure output, successful candidate
output, source and image identities, and an image archive with SHA-256 evidence.
It neither deploys the proxy nor certifies the real owner's FusionAuth session.

## Authenticated upstream context

FusionAuth remains the public caller's authentication owner. After its existing
verification and allowlist checks, the proxy revalidates the token after reading
the request body, immediately before signing. It rejects stale access and caps
the context expiry at the earlier of the token expiry and the 30-second limit.
The proxy signs a short-lived request context
containing the verified subject, issuer/resource, explicit catalog grant, exact
body and forwarded MCP-header digests. The canonical MCP server resolves that
context against its protected policy before exposing schemas or executing tools.
An absent/unreadable signing key fails protected calls closed; public OAuth
metadata remains available. Caller-supplied contexts are replaced.

The existing private tunnel and local control-plane probes use a separate
protected credential and a server-resolved fixed private principal. That secret
never belongs to the public proxy. Public proxy-key possession must not confer
private-owner authority. Requests attempting the private-header prefix are
denied by the public proxy, and the server rejects ambiguous mixed admissions.

`src/probeUpstream.mjs` initializes with an empty catalog grant. If the upstream
advertises tools, the probe sends a separately signed `tools/list` request and
requires an empty result without a continuation. Its identity must be separately
authorized by the protected server policy. It is not a FusionAuth user and cannot establish the
owner's real authenticated acceptance sequence. An old upstream that ignores
contexts and returns private instructions does not pass this probe.

Detailed deployed topology, current credential/configuration observations and
operator logs remain in the private handoff. This public directory records
source contracts, captured source provenance and CI verification only.

## Promotion contract

Use the existing canonical service and preserve its OAuth credential files,
FusionAuth/PostgreSQL dependencies, private network and least-privilege
allowlist. Resolve the public ingress and source/Unity admission boundaries
without overwriting unpublished Unity inputs or changing the active ref.

A deployment must use a reviewed immutable CI image, record the previous image
and Compose hash for rollback, verify the existing Compose owner and all
participating routes, and independently read back the running image/source and
the real authenticated client. The old duplicate container must be assigned its
actual owner before any lifecycle change. Do not start another listener or
change DNS for unrelated website traffic as a side effect of this repair.

Close issue #94 only after the actual authorized initialize/discovery/adviser/
consult/source/status sequence and negative cases meet its acceptance matrix.
