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

The existing FusionAuth verifier and OAuth bridge retain their source bytes.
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

The authentication and upstream services in these tests are explicitly test
fixtures. The workflow preserves original failure output, successful candidate
output, source and image identities, and an image archive with SHA-256 evidence.
It neither deploys the proxy nor certifies the real owner's FusionAuth session.

## Current integration boundaries

Observed on 2026-12-05 for ARPG issue #94:

- Public DNS reaches the Hostinger CDN; both required OAuth metadata URLs return
 404. The existing VPS origin, reached with the same HTTPS hostname and valid
 TLS through a local address override, returns200 and the expected resource and
 issuer. The origin result does not verify public ingress.
- Both existing proxy containers have the same original image and route, and
 their allowlist contains only `mcp_control_plane_status`. No Ashen permission
 was silently added to the running services.
- The broker's configured Unity revision differs from the canonical Director's
 current worktree. The exact configured call rejects with
 `ASHEN_UNITY_REVISION_MISMATCH`; the active worktree and ref were preserved.
- The running Sovereign MCP1.30.0 endpoint supports legacy versions through
 `2025-11-25`. It rejects modern `2026-07-28` and currently ignores an arbitrary
 list cursor. Correct proxy forwarding does not itself implement the upstream
 server's modern protocol or cursor admission contract.
- The original owner logbook is presently inaccessible through its stored
 document identity. Its pending writeback is recorded in the ARPG handoff.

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
