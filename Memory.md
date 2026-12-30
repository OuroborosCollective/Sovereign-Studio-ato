# Memory.md — Sovereign Studio ATO

> Project-local, append-only integration memory for `OuroborosCollective/Sovereign-Studio-ato`.
> Historical bootstrap created 2026-09-09 from retrievable conversation and repository evidence.
> This is not a chat transcript and not a substitute for fresh runtime readback.

## Operating contract

1. Read this file before every N+1 integration work session.
2. After each completed work block, append exactly one concise entry before any merge.
3. Every entry records: task, decisions, touched surfaces, tests/evidence, what was learned, open points, and the next safe step.
4. Append-only: do not silently rewrite old entries. If an old statement is later disproved, append a correction entry that identifies the superseded statement and its evidence.
5. Keep projects isolated. Arelorian WASD, Echoes of Aurion, ARE Agent Studio and other repositories have their own `Memory.md`.
6. A green label is not proof. Product/runtime claims require exact-revision evidence, causal readback, and where applicable immutable image/digest identity.
7. No mock, stub, fake snapshot, fake success, or workflow shortcut may stand in for a truth-path runtime source.
8. Continuity is background history only; it is not a merge/release/truth authority. Revision/digest/readback boundaries are authoritative.
9. OpenRouter is the canonical paid provider path. Legacy LiteLLM assumptions are to be removed rather than preserved. Free/keyless routing must remain independently evidenced and fail closed.
10. PatchMon/fleet health, Docker/runtime identity and revision equality are checked after integrations that affect the running product.
11. Release mode remains Draft-PR-first / no automatic merge unless the owner explicitly authorizes a specific merge step.
12. Never place secret values, credentials or private tokens in this file.

## Entry format

```text
### YYYY-MM-DD — short title
Status: VERIFIED | PARTIAL | BLOCKED | HISTORICAL
Task:
Decisions:
Touched surfaces:
Evidence:
Learned:
Open:
Next safe step:
```

---

### 2026-07-28 — N+1 evidence-gated domain foundation
Status: VERIFIED repository merge; PARTIAL runtime rollout
Task: Integrate N+1 as a domain inside the existing Sovereign Flask/PostgreSQL architecture without creating a parallel product/runtime.
Decisions:
- Preserve identity, provenance and personality boundaries.
- Keep N+1 isolated from Arelorian WASD.
- No extra N+1 container and no simulated UI/runtime evidence.
- Learning/provenance remains receipt/evidence gated.
Touched surfaces:
- N+1 domain foundation.
- `docs/SOVEREIGN_LEARNING_LOGBOOK.md` and proven-learning manifest.
- Migration 043 / N+1 persistence surfaces.
Evidence:
- PR #1059 `feat(n+1): add evidence-gated domain foundation` merged.
- PR head `3864023588db7458b28246b0522a40e9e9f6cb4d`.
- Merge commit `fb2f747c75bdf8e3e930e61340d1422b8f6f294c`.
- Historical focused verification reported 57 tests green and migration preview without production write.
- Later runtime readback established migration 043 / 13 N+1 tables live, while API rollout was rolled back because the backend required FreeLLM receipt v2 and the producer still emitted v1.
Learned: A merged schema and live database objects do not prove the API/product path. Receipt producer and consumer versions must agree before activation.
Open: Receipt-version alignment and product-level API proof remained required after the database migration.
Next safe step: Re-read current producer/consumer contracts, bind tests to the exact current revision, then require runtime/API readback before claiming N+1 live.

### 2026-07-30 — Provider-neutral deterministic agent runtime hardening
Status: VERIFIED repository merge; no deployment claim in this block
Task: Harden the real agent execution path around registry contracts, immutable inputs, owner/revision binding and semantic stream validation.
Decisions:
- Validate schema type/required/enum/additionalProperties before effects.
- Reuse one immutable parameter snapshot for authorization, hashing and execution.
- Preserve owner and revision across continued streams.
- Route the existing ToolRunner / agent-job path through the provider-neutral kernel.
- Freeze execution results before evidence binding.
Touched surfaces: Provider-neutral agent runtime kernel, tool policy/routes, execution-result/evidence boundaries.
Evidence:
- PR #1091 merged.
- Head `9c4f74c6ef206c9589408b2ee832a03073bd95f8`.
- Merge commit `77904afea686a3fd61ef80a55aa32cbf752d0161`.
- 34 provider-neutral runtime tests, 32 agent-tool-policy tests, 12 route tests, 1 full runtime E2E, 7 continuity tests.
- Canonical/deployment mirror mismatch count 0; secret-rotation candidates 0; compile and `git diff --check` passed.
Learned: Hashing is insufficient if the authorized object can later mutate or stream transitions are semantically invalid. Evidence must bind the exact executed snapshot and transition sequence.
Open: This PR intentionally contained no deployment or MCP self-update.
Next safe step: Any later runtime activation must be checked against the merged revision and runtime identity, not inferred from the merge.

### 2026-07-31 — Compile-time contract-generation pilot planned
Status: HISTORICAL planning block
Task: Define a compile-time TypeScript contract-generation pilot for MCP/receipt boundaries.
Decisions:
- Generate/align runtime validators, JSON Schema and MCP input/output schemas.
- Bind contract/toolchain hashes.
- Keep schema-valid output `SUCCEEDED_UNVERIFIED` until external readbacks establish verification.
- Fail closed when the transformer/toolchain is absent.
Touched surfaces: Issue #1115 planning around MCP contracts, runtime validation and Python/Pydantic alignment.
Evidence: Historical issue-planning record; no live runtime success is claimed by this entry.
Learned: Type compatibility and schema conformance are boundary prerequisites, not runtime verification.
Open: Implementation and current relevance must be re-read from the present repository before reuse.
Next safe step: Treat this as design ancestry only; inspect current typed boundary ownership before integrating anything derived from it.

### 2026-08-01 — Deterministic Durable Memory Forest
Status: VERIFIED repository merge; production mutation not part of this block
Task: Replace the earlier Durable Memory draft with a deterministic, append-only, provenance-bound implementation.
Decisions:
- Content-addressed/reproducible leaf and retrieval-pack identities.
- Deterministic candidate ordering.
- Fail-closed trust graph `REPORTED -> OBSERVED -> VERIFIED`.
- Receipts required for observed, verified, contradicted and invalidated evidence.
- SQL append-only enforcement with `ON DELETE RESTRICT`, UPDATE/DELETE blockers and RLS without permissive policy until runtime identity is proven.
Touched surfaces: Durable Memory Forest logic, migration/persistence contracts, canonical/deployment mirrors.
Evidence:
- PR #1143 merged.
- Head `d83029af4c5b666a552e0a46efb3a18b7ae8f27a`.
- Merge commit `1456794b178d38b835d47132e7575a25e850363b`.
- 62 targeted tests.
- Real isolated PostgreSQL migration preview succeeded and fully rolled back; no production mutation.
- CODEOWNERS pass; mirror mismatch 0; secret triage had no rotation candidates.
Learned: Random UUID identity and policy-only append semantics contradict deterministic memory. Identity and immutability must be structurally enforced.
Open: The new tables still required a separately authorized production migration/apply and runtime readback.
Next safe step: Before relying on Durable Memory, resolve current schema/runtime identity and verify the relevant tables/constraints live.

### 2026-08-01 — Environment-bound MCP execution
Status: VERIFIED repository merge; runtime persist-before-effect still required separate proof
Task: Replace the earlier MCP-execution draft with deterministic, environment-/principal-/egress-bound receipts.
Decisions:
- Content-address Principal, Credential, Egress, Installation and Execution receipts.
- Require environment/revision/principal binding.
- Hostname allow only with canonical public DNS-IP evidence; bind resolved IP into receipt.
- Anonymous credentials cannot authorize mutation.
- Enforce cross-receipt constraints, append-only SQL, `ON DELETE RESTRICT` and RLS without permissive policy.
Touched surfaces: MCP execution boundary, egress decision/receipts, migration 049, canonical/deployment mirrors.
Evidence:
- PR #1144 merged.
- Head `cce3308908b454ed0c096f2ddc8487916ea40184`.
- Merge commit `ade005a68e3521f0a601af8e807f65c5b2ba86c9`.
- 60 targeted tests.
- Isolated PostgreSQL migration preview + complete rollback; no production mutation.
- Mirror mismatch 0; no secret findings in changed domain paths; no UUID remainder in Python core and no `NOW()` in migration 049.
Learned: An egress decision receipt does not prove the runtime persisted it before performing the effect.
Open: Persist-before-effect ordering and live runtime integration remained separately provable obligations.
Next safe step: For any MCP mutation claim, require actual environment principal, receipt chain and effect/readback from the same run.

### 2026-08-01 — Free/paid routing evidence separation
Status: PARTIAL
Task: Diagnose FreeLLM/Revolver/OpenRouter availability without conflating provider funds, user credits and route readiness.
Decisions:
- Keep provider account funding separate from product-user `provider_funded_credits`.
- Do not mark a paid route unavailable merely because a test user receives internal-credit HTTP 402.
- Keyless/free readiness requires real canaries; no fake key or SQL readiness patch.
Touched surfaces: FreeLLMAPI/Revolver routing, OpenRouter paid path, internal credit gate.
Evidence:
- Historical readback: nine FreeLLMAPI/Revolver routes double-canary approved; FreeLLMPool reported 0 ready.
- The observed `paid_credits_required`/402 was traced to internal user credit state, not proof that the Sovereign OpenRouter account lacked funds.
- No real paid completion canary was completed in that block.
Learned: Provider transport health, provider account funding and application-user spending authorization are three different truth boundaries.
Open: Paid OpenRouter completion and current free/keyless route inventory require current canaries.
Next safe step: Resolve current routing implementation first; use OpenRouter as canonical paid path and prove each free/keyless route independently.

### 2026-08-19 — HERO-1 MCP smoke attribution correction
Status: PARTIAL / corrected evidence attribution
Task: Smoke-test GitHub MCP connectivity and PR workflow behavior.
Decisions:
- Separate read/auth evidence from write evidence by actual tool used.
- Do not credit GitHub-MCP with a write that was performed through runtime-tools.
Touched surfaces: MCP smoke evidence and Draft PR #1575.
Evidence:
- Historical main `a688ffd74147cb806530665b4ddd3db790ce91b4`.
- Draft PR #1575 head `12c90b57fa3f832e70a3929b5fcc6d7c0d66c57a`.
- GitHub-MCP auth/read was verified; the actual write/PR creation used runtime-tools and therefore did not verify GitHub-MCP write capability.
Learned: Tool attribution is part of provenance. The same final GitHub object cannot prove which transport/tool created it.
Open: GitHub-MCP write capability remained unproven by that test.
Next safe step: When testing a connector, bind evidence to the exact invoked tool/transport and independently read back the resulting object.

### 2026-08-19 — OmniRoute managed runtime startup repair
Status: VERIFIED repository merge; historical runtime lane, not current routing authority
Task: Repair the managed OmniRoute container restart loop without weakening its sandbox/security contract.
Decisions:
- Remove only the `/tmp` tmpfs that hid the image-owned startup helper.
- Keep read-only root FS, non-root, no-new-privileges, cap-drop and private network.
- Put temp data under `/app/data`.
- Generate OmniRoute runtime secrets only during confirmed managed deployment; never store/return secret values.
- Do not set the route ready in SQL; require models + two real keyless chat canaries first.
Touched surfaces: Managed Compose template, secret-env provisioning, OmniRoute runtime.
Evidence:
- PR #1579 merged 2026-08-19.
- Head `a28142e4f2cc004718ff9ec6d4ed658f83bff481`.
- Merge commit `ae273c23e81f1d64435a4f92228be7661c4eeb88`.
- Original live failure: pinned OmniRoute image restarted with exit 127 because `/tmp/check-permissions.sh` was hidden.
- Local evidence: 7/7 OmniRoute compose tests, 31/31 managed-compose tests, 15/15 installer-contract tests, 8/8 continuity tests, clean diff/schema diagnostics/secret triage.
Learned: Container hardening can accidentally mask files required by the immutable image. Security controls need runtime evidence, not only static intent.
Open: The PR itself explicitly did not claim runtime green. Later architecture retired OmniRoute execution; this block remains historical only.
Next safe step: Do not resurrect historical OmniRoute assumptions. Re-read current OpenRouter/free routing ownership before touching transport code.

### 2026-08-19 — Continuity removed from authoritative gating
Status: VERIFIED design directive
Task: Remove Continuity from merge/release/truth authority while keeping passive historical logging.
Decisions:
- Continuity may observe and record but must not block/authorize workflow, merge, release, visibility or truth.
- Replace Continuity dependencies with hard revision, digest, ancestry and readback checks.
Touched surfaces: Revision Guardian/CI gating philosophy and continuity ownership.
Evidence: Historical implementation/readback recorded Revision Guardian/CI decoupling and current-main ancestry remaining a hard check.
Learned: Historical consistency is useful context, but it must not become a circular truth source.
Open: Any remaining code path that still treats Continuity as authoritative is architectural drift.
Next safe step: Architecture scans must flag blocking/authoritative Continuity references and move authority to revision/digest/readback boundaries.

### 2026-08-20 — Fortified fleet hardening branch
Status: HISTORICAL, not merged by this block
Task: Harden fleet application semantics and verifier behavior.
Decisions:
- Investigate and fix double-apply race and shallow-copy behavior before integration.
- Keep the branch out of main until the actual issues and runtime effects are closed.
Touched surfaces: Fleet hardening branch `hardening/fortified-fleet`.
Evidence:
- Historical head `abb931ad...`.
- 36/36 tests and 12/12 verifier checks reported green.
- Two real defects were still identified: Double-Apply-Race and Shallow-Copy.
Learned: A passing verifier suite does not erase defects discovered by causal review.
Open: Branch history is not current product truth; current code must be inspected before reusing any fix.
Next safe step: Treat the branch only as ancestry; re-derive any needed change against current main and runtime.

### 2026-08-25 — Live Monitor made the primary repository-scoped runtime surface
Status: VERIFIED repository merge
Task: Make the permanent Live Monitor the primary runtime surface and bind projections/previews to repository/job/workspace authority.
Decisions:
- Keep monitor projections bound to active repository/job/workspace.
- Preserve Runtime Unit Tests rather than hiding/removing the gate.
- Attribute CI coverage only to commands workflows actually execute.
- Scope immutable repository previews to signed user/repository/revision authority and fail closed on content handling.
Touched surfaces: Frontend primary monitor, repository preview scope, coverage attribution, smoke behavior.
Evidence:
- PR #1689 merged.
- Head `a2cf0907d1ce29a1fe4126b8a895a972e76644f0`.
- Merge commit `17470370fc2559afce5205f597e7ee2f5189b61e`.
- PR verification: 29 GitHub-access-helper tests, 27 internal-file-tool tests, GitHub scope authority contract, Continuity/ledger contracts, canonical/deployment mirrors mismatch 0, clean git diff.
Learned: The user-facing primary surface must reflect durable backend/repository truth, not a transient local chat choreography.
Open: Later work showed the Draft-PR end-to-end path was still not product-proven despite real components existing.
Next safe step: Judge monitor capability only by a real UI -> backend job -> workspace/tests -> GitHub object -> independent readback chain.

### 2026-09-09 — Runtime/repository identity mismatch and Secret-Egress proof requirement
Status: BLOCKED for revisionsame production-green claim
Task: Re-check current main, deployed MCP/PatchMon identity and the meaning of `secretValuesReturned=false`.
Decisions:
- Introduce the SSEP principle: `secretValuesReturned=false` is trustworthy only when derived from an executed egress scan/guard over the actual outgoing payload and resolved credential context, not a missing/default boolean.
- Continue requiring revision equality and immutable runtime evidence before product green.
Touched surfaces: Current repository/runtime identity, secret-egress truth boundary, PatchMon/fleet readback.
Evidence:
- Current main at this backfill workspace: `4d95c4525cfd43021e961cdfa4f0e7c3bda110be`.
- Workspace is clean and exactly based on that main.
- Deployed MCP revision readback: `4cff0bcfd579cfe37280999a8c69069aa0485dd6`.
- Runtime identity says container healthy / MCP protocol ready / broker RPC ready, but deployed immutable image digest is unavailable and deployed MCP revision is not current main.
- Therefore current repository/runtime resolver reports evidence gaps and does not establish revision-equal production green.
Learned: Healthy runtime and correct source are independent dimensions. `healthy=true` cannot substitute for exact source/runtime identity.
Open: Current deployed-MCP digest and revisionsame deployment remain unproven.
Next safe step: Before any production-green claim, obtain exact runtime image/digest plus revision binding and PatchMon/fleet readback from the same deployed candidate.

### 2026-09-09 — Frontend-to-GitHub Draft-PR product path repair
Status: BLOCKED acceptance; repair PR open/draft
Task: Make a real user mission in the product frontend reliably reach workspace execution and create an independently verifiable GitHub Draft PR.
Decisions:
- A repair PR is not acceptance evidence that the product created a Draft PR.
- Keep current-session repository job identity across reload/long-running readback instead of duplicating jobs.
- Preserve explicit publication confirmation.
- Accept opaque GitHub installation credentials at input boundaries while redacting them before event/log truncation; input acceptance does not grant write authority.
- Required regressions stay inside existing required gates rather than creating side-channel PR runners.
Touched surfaces: Frontend repository mission, backend agent/job/token handling, CI placement, Draft-PR publication/recovery flow.
Evidence:
- PR #1893 `fix(frontend): make Draft PR flow survive real repository runs` is open and Draft.
- Current PR head at historical backfill: `2ebf7aa8ef76585b372901ba40974aef8dc260e6`; base `4d95c4525cfd43021e961cdfa4f0e7c3bda110be`.
- Mandatory backend run cited in PR: 1315 passed, 1 skipped on an exact source checkout; independent pytest artifact hash recorded in the PR.
- Historical browser/live-backend run reached real POST `/api/user/agent/swarm/run` but failed on GitHub credential format; later production-canary attempts also failed to establish the terminal Draft-PR chain.
- Current acceptance statement remains: deployed frontend -> corrected backend -> real workspace/test evidence -> independently verified GitHub Draft PR is not yet proven.
Learned: Real code for prepare/create plus green unit tests still does not prove the product corridor. The proof must traverse the actual frontend and independently verify the GitHub artifact/head/content/state.
Open: Exact live authenticated execution, workspace/test evidence, Draft PR creation, independent GitHub readback, and final production revision/PatchMon readback.
Next safe step: Continue on #1893 without merge until the exact-head required gates and a real authenticated frontend mission produce the independent GitHub Draft-PR proof. Then append a new Memory entry with the successful or failed evidence before any merge.

### 2026-09-09 — Historical Memory.md bootstrap
Status: PARTIAL until Draft-PR checks complete
Task: Create the first project-root append-only integration memory from retrievable Sovereign engineering history.
Decisions: Keep project histories separated and future entries concise, append-only and evidence-bound.
Touched surfaces: Root `Memory.md` only.
Evidence: Draft PR #1896 was created from base `4d95c4525cfd43021e961cdfa4f0e7c3bda110be`; architecture inventory/snapshot/drift/assessment were executed; PatchMon readback showed 4/4 expected components running and HTTP 200; the fleet rollout gate remained closed because exact revision/workflow binding was not established.
Learned: A useful learning memory is a curated provenance ledger rather than a raw transcript.
Open: Draft-PR checks are still running; no merge is claimed.
Next safe step: Re-read the final diff and exact-head checks before any merge.

---

## Backfill boundary

This file captures the retrievable Sovereign integration history that materially affects current architecture and future N+1 work. It intentionally does not pretend to contain every chat sentence. If an older work block is recovered later, append it as a new `Historical recovery` entry with its original date/evidence; do not rewrite the existing chronology.

### 2026-09-09 — vNext authentication, safe evidence and run-blocker projection
Status: PARTIAL; Draft-PR acceptance remains BLOCKED
Task: Continue frontend replacement on #1894 without simulated success or automatic merge.
Decisions: Share an HTTPS auth/agent origin; verify browser-cookie identity; replace credential-bearing HTML step reports with metadata-only evidence; let persisted run blockers override stale job activity. Preserve concurrent cleanup/diagnostic changes.
Touched surfaces: vNext adapter/phase projection, live E2E TLS/session/reporting helpers and regressions.
Evidence: `2c30e65ddb0149c2ad71ba208534fe19f7b1cbdf`, Release Verification `34413236398/102672270269` passed. Live `34412996576` on `5beadf98...` proved authenticated HTTPS identity but returned `CHANGED_FILES_MISSING`, zero changed files/diff/tests, tool calls without mutation, and zero Draft PRs; artifact `10128088804`, ZIP SHA256 `9e4f1cb6248996cb32220ef7ea05ef218ae58a09b276bf34c93fb4c8dc0367bf`. Local phase regression replayed 71 genuine run observations within 131 assertions. Detailed receipts: #1894 comment `5609776468`.
Learned: HTTP-200 login is not a session proof; traces-off does not prevent HTML Fill-step credential leakage; a running linked job must not hide a blocked parent run.
Open: Real workspace mutation/test evidence, five independently verified Draft PRs and production/PatchMon proof. Issued test keys were revoked; old credential-bearing HTML artifacts and test-account rows were not deleted.
Next safe step: Read exact-head live run `34413640219`, inspect actual failed repository tool calls, and repair their cause. No merge/deploy until the full corridor is proven.


### 2026-09-10 — FreeLLM single-agent default with opt-in swarm
Status: PARTIAL; source/regression verified, production live proof pending
Task: Make normal vNext write/repository jobs run as one FreeLLM foreground agent while keeping the multi-agent swarm as an explicit feature.
Decisions: vNext defaults to `mode=free` + `agentMode=single`; single-agent preserves FreeLLM revolver candidates with zero background agents; swarm is opt-in and fails closed with `SWARM_CAPACITY_NOT_READY`; no automatic Free-to-Paid fallback.
Touched surfaces: vNext execution selector/request adapter; cognitive swarm start contract and shipping mirror; backend/frontend/Playwright regression contracts.
Evidence: Draft PR #1908 exact head before this append `a182bdbee024b3f404f170fe1a8a1d14fadcc9ed`; Agent Runtime and full Release Verification passed including typecheck, runtime units, Web/Android build, Artifact Smoke, Playwright Smoke and Integration Gate. Earlier production Five-Path runs `34535312135` and `34536426012` both reproduced `FREELLM_RATE_LIMITED` before repository mutation, motivating a normal single-agent path independent of swarm readiness.
Learned: Swarm capacity is an optional acceleration capability, not a prerequisite for an ordinary repository-writing product path; free transport and agent topology must be separately selectable and evidenced.
Open: Merge/deploy exact revision, then prove deployed vNext single-agent workspace mutation/tests and five independently read-back GitHub Draft PRs; provider backoff may still require an explicit new-run retry UX.
Next safe step: Re-run exact-head gates with this Memory entry, merge only if green, deploy exact merge revision, then execute the protected Five Real UI Paths as single-agent.

### 2026-09-11 — Internal Agent Job toolplane decoupled from external MCP broker
Status: VERIFIED source/regression; production live proof pending
Task: Remove the external ChatGPT MCP/broker as a prerequisite for normal backend Agent Job repository reads, writes, diffs and tests.
Decisions: Internal repository tools bind evidence to the executing backend revision/image plus the target workspace Git base as separate identities; ChatGPT MCP identity remains only for true external MCP/operator effects; historical v1 MCP receipts remain append-only while new internal calls use `sovereign.agent-execution-receipt.v1`.
Touched surfaces: Agent run receipts, repository tool execution, run-store receipt persistence, live-workspace receipt projection, migration 062 and the Required Agent Backend test lane; canonical/deployment mirrors remain paired.
Evidence: Deployed baseline `64bbf428c5646b922cad0e9499c5de3b5457fd0a`; Five Real UI Paths run `34542861497` reached FreeLLM single-agent repository execution but failed three pre-tool attempts with zero persisted tool rows; PR #1912 head before this append `c1da1ae313a23e7bc921e2887f8b9524aa82d23c`; Agent Backend run `34548069921` passed with 1269 tests + 1 skipped including five new internal-toolplane identity regressions; Release Verification `34548069971` passed Runtime Units, Typecheck, Web/Android, Artifact Smoke, Playwright and Integration Gate.
Learned: A backend Agent Job already owns an isolated workspace and must not call the hardened external ChatGPT MCP merely to prove its own file/Git/test execution; repository provenance, backend runtime provenance and external MCP provenance are distinct trust boundaries.
Open: Merge/deploy the exact reviewed revision, apply/read back migration 062, prove backend runtime/image equality, then rerun Five Real UI Paths and require 5/5 independently verified Draft PRs.
Next safe step: Re-run exact-head gates after this append; merge only with explicit Owner authorization, then immutable deploy + PatchMon/runtime readback + protected Five-Path proof.

### 2026-09-11 — Refresh LLM boundary bindings after internal toolplane split
Status: VERIFIED static integration; production rerun pending
Task: Refresh the two reopen-on-change LLM boundary bindings changed by #1912 without changing runtime behavior or reviewed classifications.
Decisions: Preserve both candidates as STRUCTURED_POLICY; update only deterministic file-hash bindings with the repository reconciler; no new/removed candidates and no Owner classification decisions.
Touched surfaces: `config/architecture/llm-tool-boundary-review-ledger.json` only.
Evidence: Source `2193e7e85ac21422e75bdce6bfb8df39f0fdf61f`; reconciliation preserved 79 candidates with 2 `fileSha256` drifts, 0 new, 0 removed, 0 Owner decisions, `safeToApply=true`; ledger SHA-256 `01377a9725c6ad28a52cff90d2b9dbf0658db3049e6e2b80a4b3135b36afca0a`; PR #1914 code head `c6f2dac0f91aba30859cf41a40dd34dc03fadb9e` passed all five exact-head workflow families including Release Verification.
Learned: `reopenOnChange` correctly catches static evidence drift after legitimate structured-policy source edits; reviewed classifications should be preserved while bindings are refreshed, not bypassed.
Open: After merge, the new exact main still requires coordinated immutable release, migration-062/runtime readback, PatchMon/Fleet revision equality, and the protected 5/5 Single-Agent Draft-PR proof.
Next safe step: Re-run all exact-head gates with this Memory entry and merge only after a specific Owner approval.

### 2026-09-11 — Consolidate stale open PRs onto current Sovereign main
Status: VERIFIED source/regression integration; production rollout pending
Task: Collapse useful source/test changes from stale open PRs onto current main and remove obsolete/duplicate PR debt without restoring retired frontend paths or stale generated evidence.
Decisions: Port only GitHub-confirmed source/test surfaces; exclude generated/security reports, old boundary/Continuity ledgers, Jules metadata and retired chat/App-shell changes; close duplicates/obsolete PRs instead of regressively merging them; preserve canonical/deployment mirrors for cognitive-swarm JSON hardening.
Touched surfaces: Credential redaction, deterministic sorting, agent/pattern/telemetry/brownfield/tick-window hot paths, URL validation, product accessibility, generated-file review, cognitive-swarm JSON input validation and focused regressions across PR #1916.
Evidence: PR #1916 source head `da203c110a2f6b3a04c07dfba8a56dd6c6658700`; exact changed-path readback contained 23 expected source/test files and no generated/security/ledger/helper-workflow artifacts; Boundary Ledger Drift `34553468467`, Agent Backend `34553468690`, Release Verification `34553468435`, Continuity `34553531243` and Integration Plan `34553531244` all succeeded; useful intent from #1764, #1766, #1767, #1770, #1774, #1780, #1785, #1811, #1819, #1830, #1844, #1845, #1847, #1848, #1909, #1910 and #1915 was consolidated while #1834, #1843, #1854 and #1857 were closed as duplicate/obsolete.
Learned: Old bot PR branches are not safe merge units after long-lived main drift; GitHub PR file identity plus exact-current source reapplication is the reliable boundary, while historical generated evidence must be regenerated rather than imported.
Open: Final code+Memory head still requires exact-head gates before merge; dependency PRs #1903–#1906 remain to be integrated/closed, followed by a zero-open-PR readback and then coordinated production/runtime evidence including migration 062 and Five Real UI Paths.
Next safe step: Re-run all exact-head gates on the Memory-appended #1916 head, merge on success under the standing Owner zero-open-PR authorization, then complete the dependency wave and prove the open PR list is empty.

### 2026-09-11 — Restore current-main LLM boundary gate and activate Migration 062
Status: VERIFIED source/regression and live DB schema; production rollout pending
Task: Repair the exact-current-main LLM boundary ledger drift and close the live Migration 062 contract gap before production/Five-Path proof.
Decisions: Preserve all 79 reviewed boundary classifications; update only four deterministic SHA/line bindings; apply Migration 062 only after rollback-only preview; do not infer production green from image availability or healthy old containers.
Touched surfaces: `config/architecture/llm-tool-boundary-review-ledger.json`; live `agent_run_receipts` schema/constraints/index.
Evidence: Main `423d57e641adc105971adbb8437af43940a3290b` failed LLM Runtime Boundary run `34577290992`; deterministic reconcile found 4 binding drifts, 0 new/removed candidates, ledger `21371ef8c4621bcf00ecc41d088c9cb949bf347a9d5ca65d4cd1f516d7f3bef6`; PR #1917 pre-Memory head `2267567957d9eb0c98dc2e3cb82c21768b3a43bc` completed all exact-head checks with no pending/failed gates; Migration 062 SHA-256 `2945c62de6dfb8bcbf0bcbe4c9958c0b8b994ca6465bf77e88fcd7182c72b7a2` previewed with rollback, then live readback showed all five `execution_*` columns, nullable legacy MCP fields, dual receipt constraints and `idx_agent_run_receipts_execution_revision`.
Learned: Table-count parity and an `APPLIED` status do not prove a migration; the live column/constraint/index readback is the causal database evidence.
Open: Current main is still not runtime-equal to its immutable backend image; coordinated release, PatchMon equality and 5/5 real vNext Single-Agent Draft-PR paths remain required.
Next safe step: Re-run #1917 on the Memory-appended head; merge only after the exact head is green and Owner authorization is satisfied, then prove immutable deployment/runtime equality before Five Real UI Paths.

### 2026-09-11 — Make Five Real UI Paths causally prove free single-agent Draft PR publication
Status: VERIFIED source/regression; production rollout and 5/5 live proof pending
Task: Close the remaining Five-Path evidence gap so the new vNext frontend proves its actual free single-agent request, internal job/workspace execution and GitHub Draft-PR publication chain.
Decisions: Observe only allowlisted request/runtime fields and never mission/credentials; require `mode=free` + `agentMode=single`, `free_single_agent` foreground=1/background=0, real mutation/diff/tests and exact job/workspace identity; label the EXTERNAL WRITE CONSENT inline group; independently fail closed on the emitted five-path evidence artifact.
Touched surfaces: Five-path Playwright lane, secret-safe runtime/request observer, runtime-evidence verifier, vNext PublicationInspector consent accessibility and focused regressions.
Evidence: PR #1918 code head `3a57f98d0095831276afb8282f706b9447d42517`; Release Verification `34593780545`, Agent Backend `34593780471`, Integration Plan `34593780498` and Continuity `34593780552` all completed successfully on that exact head; seven code/test/workflow files changed before this append and no review threads were open.
Learned: Five successful Draft PR objects are insufficient unless every one is causally bound to the browser request and backend execution topology; the exported evidence also needs an independent fail-closed verifier.
Open: Merge the exact Memory-appended head, deploy the resulting main revision immutably, prove Migration 062/PatchMon/runtime equality, then run and independently inspect the protected five-path workflow.
Next safe step: Re-run all exact-head gates after this Memory append; merge only when terminal green, then perform revision-equal release/deploy before the live 5/5 proof.

### 2026-09-11 — Bind Five Real UI Paths to the deployed backend revision
Status: VERIFIED source/regression; live 5/5 proof pending
Task: Prevent the Five-Path evidence artifact from passing on a valid but non-deployed Git SHA.
Decisions: Read `/health` through the configured production backend origin; require live `sourceRevision` plus immutable `imageDigest`; fail closed unless the evidence SHA equals the running backend revision.
Touched surfaces: `scripts/verify-five-draft-pr-runtime-evidence.mjs` only.
Evidence: PR #1920 code head `dddcd6b9882093c3a6ea08b52e45bf3ca37a2100`; Agent Runtime, Revision Guardian, Integration Plan and Continuity succeeded; Release Gate typecheck, runtime units, Web/Android build, Artifact Smoke, Playwright Smoke, Integration Gate and Release Summary all succeeded on the same head. The preceding main `435339195e8c0fc6d5e43fefc10db9c705d6105f` was independently deployed with exact backend/MCP digests and PatchMon verification after coordinated-release attempt 2.
Learned: A syntactically valid source SHA is not deployment evidence; the browser evidence must be bound to the runtime identity it actually exercised.
Open: Re-run exact-head gates on this Memory-appended head, merge, deploy the resulting new main revisionsame, then execute and independently verify the real 5/5 Draft-PR paths plus cleanup.
Next safe step: Merge only after the Memory head is terminal green; then coordinated release and the protected owner-triggered Five Real UI Paths on the exact deployed main.

### 2026-09-11 — Restore JSON-native parameters at the repository-tool effect boundary
Status: VERIFIED source/regression; production rerun pending
Task: Repair the provider-neutral repository-tool bridge after the live Five-Path run opened its circuit with seven tool calls, three consecutive failures and zero confirmed mutations.
Decisions: Keep canonical parameter snapshots immutable for policy/hash/evidence, but recursively thaw mappings/arrays to JSON-native `dict`/`list` only immediately before the authorized ToolRegistry effect; preserve canonical/shipping mirror parity.
Touched surfaces: `backend/agent_runtime/tools/base.py`, shipping mirror, and provider-neutral real-Janitor regressions.
Evidence: Live Five-Path run `34597592175`, artifact SHA-256 `cc0d64e05080e490318c17333f40bae6810c02c2156869c1352bd5a041c3b695`; PR #1924 pre-Memory head `5488a63ffa25f003902f3d697e79168e705d7f74`; Agent Backend `34599803085` executed the new real `DynamicJanitorTool` bridge regression within `1270 passed, 1 skipped`; Release Verification `34599803118`, Code Quality, Security, Android and CodeQL all succeeded; canonical/shipping `base.py` blobs matched.
Learned: Immutable evidence containers cannot be passed shallowly into JSON-contract tools; a frozen array becoming a tuple is enough to turn an authorized valid tool call into a policy failure and contribute to the circuit breaker.
Open: This source fix does not prove that all three original live tool failures shared the same cause; exact-main deployment plus a fresh real Free-Single-Agent repository mutation readback must decide that.
Next safe step: Re-run every exact-head gate on this Memory-appended head, merge only when terminal green, deploy the resulting main immutably, then rerun one bounded real repository mission before continuing to deterministic backend closeout and simplified Draft-PR consent.

### 2026-09-11 — Bind vNext missions to product repository context
Status: VERIFIED source/regression; production rollout pending
Task: Prevent normal vNext repository mutations from degrading to conversation merely because the user did not repeat a GitHub URL in the mission text.
Decisions: Bind the control-surface repository context to `mode=free`, `agentMode=single`, `intentMode=repository_execution`; allow only an explicit GitHub URL as a bounded target override; keep swarm/worker/queue expansion out of this Draft-PR-first fix.
Touched surfaces: vNext repository-bound production adapter, adapter context, focused repository-binding regression.
Evidence: PR #1925 pre-Memory head `9b4f2d2166306279d3bed88ba7739b35f60bdd5b`; Sovereign Agent Backend, Continuity and Integration Plan workflows succeeded; Release Verification passed revision integrity, runtime canary contracts, typecheck, Runtime Unit Tests and Artifact Smoke on the same head.
Learned: Prompt text must not decide repository capability when the product already owns a repository context; otherwise a valid mutation request deterministically collapses to conversation.
Open: Agent Zero A2A/shared-workspace execution, deterministic backend closeout and the real UI-to-GitHub Draft-PR proof remain separate runtime obligations.
Next safe step: Re-run relevant gates on the Memory-appended head, merge #1925, then integrate Agent Zero A2A against the shared Sovereign workspace and prove one real Draft PR before scaling to 5/5.

### 2026-09-13 — Bounded Agent Zero operator diagnostics (#1935)
Status: CI_VERIFIED; production diagnostics and product E2E pending.
Änderung: Zwei feste Broker-/Host-Tools für Backend-Prozess-/Key-Readback und A2A-Submit/Poll mit dauerhaftem Claim vor Submit und ohne Resubmit bei unbekanntem Ausgang; Installer-/Registry-Verträge aktualisiert und Browser-Smoke an den bereits gemergten #1925-Request gebunden.
Erkenntnis: Default- und optionale private Registry sind getrennte Verträge (253/256 Tools); Paketmetadaten und gesunde Container beweisen weder geladene Servermodule noch einen erfolgreichen A2A-Task.
Evidence: Code-Head `db01156a9f863c5bbb8c358954e81bdf61fafcef`; MCP `34728550936` mit 1041 passed/12 skipped, Launcher-Import und Container-Build erfolgreich; Release Verification `34728529691` einschließlich Playwright und Integration Gate sowie Agent Runtime `34728529729` erfolgreich. PatchMon-Readback: 4/4 gesund, HTTP 200, bestehendes Backend-Image `sha256:1642ac13ebf26580a6211c91e9faf39b007a322d2e42033b48b44e7223660524`.
Offen: Exakte Checks nach diesem Eintrag, explizite Operator-Release-Freigabe, immutable Deployment und Registry-/Prozess-/HTTP-Readback; #1930 bleibt auf `06bc26fdb2ff62be4cadb73a94dc358210dfa511` ohne finalen Memory-Eintrag oder Merge bis zur vollständigen Live-/Five-Path-Evidence.

### 2026-09-14 — OpenRouter-Katalogidentität und kanonischer Restore-Vergleich (#1949)
Status: TESTED_AT_REVISION; endgültige CI-/Release-/Runtime-Abnahme nach diesem Eintrag offen.
Änderung: Neue Paid-Routen erhalten modellstabile IDs; Upsert nach `model_id` erhält bestehende Primär-/Fremdschlüssel. Paid-Abgleich und Paid-Lesemodelle bleiben im eigenen Namensraum und verändern die separate Free-Route nicht. PostgreSQL-Metadatenclients verwenden für Quell- und Restore-Rolle denselben `search_path=pg_catalog`; sämtliche Struktur-, Zeilen- und Vault-Vergleiche bleiben aktiv.
Erkenntnis: Die August-Fehler in Migration 021 und im Free-Typvergleich waren bereits behoben. Der aktuelle Paid-Fehler entsteht durch wechselnde Default-/Root-Zuordnung bei zwei Unique-Constraints. Die tatsächlich gescheiterte Restore-Probe zeigte außerdem rollenabhängig unterschiedlich qualifizierte Fremdschlüsseldefinitionen; ein Fehlerlabel ersetzt keinen Ursachenbeweis.
Evidence: Memory vor Integration gelesen; Basis `24c52e6eb0712f8510d1791a1ef3ed60ec278ff6`, Code-Head `0fbf44ee4bcc18c19f2168bb8677a735da159044`. 8 Identitäts-/Namensraumregressionen und 26 Fleet-Regressions bestanden; Required Agent Runtime Tests auf diesem Head erfolgreich. Echter PostgreSQL-15.1-Preview reproduzierte die alte UniqueViolation und prüfte Wiederholung, ID-/FK-Erhalt und Free-Isolation mit Rollback/Cleanup, SQL-SHA `d1398d79e8974675aa025934f9afd6ed203a99f766c67f8d2c31aaa4bfe39b65`. Read-only Suchpfadexperiment am selben Live-Schema: SQL-SHA `0f309745fdf3d46b9b04c1d8e4b23cefa89f488f78d9b9da345f26a18084ea9a`.
Offen/Nächster Schritt: Finale Exact-Head-Checks einschließlich Guardian, freigegebener Merge, immutable Backend-/MCP-Rollout und frischer Provider-/Docker-/PatchMon-Readback. Host-Wartung erst nach erfolgreicher wiederholter echter Restore-Probe mit aufbewahrtem Backup. Aktuell 6 Paketupdates, keine Security-Updates; kein Patch/Reboot ausgeführt. Test-Fixtures sind keine Produktions- oder Provider-Evidence.


### 2026-09-14 — Server-owned Agent Zero repository reconciliation (#1951)
Status: CI_VERIFIED; production rollout and live 5/5 proof pending.
Task: Remove client polling as the lifecycle owner for nonblocking Agent Zero repository jobs after live Five-Path evidence showed the shared workspace mutating after the browser runner had already stopped polling.
Decisions: Reconcile persisted `agent-zero-a2a:*` jobs from the production backend, keep claim refs quarantined, reuse the existing persisted `external_ref` CAS for idempotent closeout, fail closed on bounded stalls without resubmit, and give the protected Five-Path lane a bounded 10-minute repository window.
Touched surfaces: Agent job store/repository execution canonical+shipping mirrors, production Gunicorn bootstrap, repository-execution regressions, required Agent Backend gate, Five-Path E2E timeout.
Evidence: Base `8ce58dbeac5ab9b5d98ea7e51d31946b5592c710`; reviewed code head `ada5ca88085c0050dcac7e0a94c1e01d1a0ecdd0`; Agent Backend run `34865744937` passed 1294 tests + 1 skipped including `test_repository_execution.py`; Release Verification `34865744954`, Boundary Ledger `34865744980`, Integration Plan `34865744942` and Continuity `34865744993` all succeeded; PR #1951 reported `mergeable=true`, `mergeable_state=clean` before this append.
Learned: A2A submission plus eventual workspace mutation is not completion if lifecycle reconciliation is owned by a browser poller; asynchronous repository work needs a durable server-owned reconciler while effect ownership remains CAS-bound.
Open: This entry does not claim production fixed; the Memory-appended head must pass exact-head gates, then the merged revision needs immutable backend deployment/readback and a fresh real 5/5 Frontend → Agent Zero → Draft-PR causal proof.
Next safe step: Re-run exact-head required gates on this Memory head, merge #1951 only if terminal green, deploy/read back the immutable backend revision, then rerun and independently verify Five Real UI Paths.

### 2026-09-14 — Five-Path timeout hierarchy aligned (#1952)
Status: CI_VERIFIED; live 5/5 proof still pending.
Task: Correct the protected Five-Path harness after the post-deploy run on `656e029...` was killed by Playwright at ~300 s even though repository readiness was allowed 600 s.
Decisions: Keep product/A2A runtime unchanged; set each live path budget to repository-ready timeout plus 300 s and extend the serial workflow budget to 90 minutes.
Touched surfaces: `tests/e2e/five-draft-pr-paths.spec.ts`, `.github/workflows/e2e-testing.yml`.
Evidence: Base `656e02911322004736ad0f16b2c49272fe2b7e76`; code head `133aa5047c12fbcf02f97812288bea8acd927cb8`; failed live run `34869905753` timed out at 300324 ms; Agent Backend `34871533422`, Release Verification `34871533338`, Integration Plan `34871533345`, Continuity `34871533398` all succeeded; Wolfram budget check confirmed 600 s inner wait < 900 s per-test bound and 90 min workflow leaves 15 min slack across five maximum paths.
Learned: A bounded inner wait is ineffective when the enclosing test has a shorter timeout; timeout hierarchy must be monotonic from operation to test to workflow.
Open: This does not prove the Agent Zero corridor green; the protected 5/5 live run must be repeated after merge on exact deployed revision.
Next safe step: Re-run exact-head gates on this Memory-appended head, merge only if green, then perform exact-revision rollout/readback and the protected 5/5 Draft-PR proof.

### 2026-09-15 — A2A task-loss workspace-first recovery (#1971)
Status: CI_VERIFIED; production 5/5 proof pending.
Task: Repair the live lost-A2A-task closeout failure without re-solving Draft-PR creation, and remove two false-red CI paths.
Decisions: Treat the owned shared workspace—not transient A2A task retention—as repository-work truth: changed workspace closes out without resubmit; verified-empty workspace permits one CAS-bound recovery submit; unverifiable workspace blocks without resubmit. Missing ATO is a clean no-op; delayed supplemental dispatch after an exact PR closes is a clean no-op while unknown provenance still fails closed.
Touched surfaces: Repository execution canonical/shipping mirrors, repository/workflow regressions, ATO workflow, supplemental coordinator.
Evidence: Live `main@5a682f8407536d6f7ccbc0b6908a9d04e8fdd434` Five-Path run `34938782265` / artifact `10384124194` (`sha256:c9dd856c6dbebcdd25b29d3b2d1707e933cb8a2850c64d2edee4f4584296b737`) exposed TaskLost→retry-claim blocking after ~112s; guarded patch run `34977042660` passed 19 repository-execution tests; reviewed head `75b13f04ee84b6b44fa122eca35c04432e56cfa8` passed Agent Backend `34977685372`, Release Verification `34977685253`, Boundary Ledger `34977685300`, Integration Plan `34977685238`, Revision Guardian, and immutable PR-image validation `34977807411` with local OCI digest `sha256:f22e38f94abfae330856a9a34fffc2b51c20205eed8582ad5c219a95eb64e2c7`.
Learned: `tasks/get` loss proves only loss of transient executor identity, not loss of repository work; Draft-PR machinery already exists, while workspace mutation/evidence must remain the durable causal boundary.
Open: Production is not yet proven on this change; final Memory head must pass exact-head gates, then merged main requires coordinated immutable rollout/readback and a fresh protected Five-Path 5/5 run.
Next safe step: Rerun exact-head gates on this Memory head, merge #1971 only if terminal green, deploy/read back exact merged revision, then require fresh 5/5 and return to 0 open PRs.

### 2026-09-16 — vNext reload, ocular geometry and backend pnpm recovery (#1978)
Status: VERIFIED code/runtime candidate; final Memory-head revalidation and merge pending.
Task: Repair mobile vNext session loss on reload, the shrunken ocular header and repository closeout failing when `pnpm` was absent from the production backend image.
Decisions: Restore persisted repository runs only from authenticated backend job readback (skip non-repository jobs, never blind-resubmit); restore original eye geometry while keeping mobile visibility; carry Node 22 + pnpm 9.12.2 in the immutable backend image with canonical package shims.
Touched surfaces: vNext App/adapter/ocular contracts, browser reload E2E, backend Dockerfile and deployment contract test.
Evidence: Pre-read completed before integration; PR #1978 code head `c015c394c0e9e3ef37ec25545ddd8ce14fd184c9`; Release Verification `35084387703` and Agent Backend `35084387565` passed; immutable publish `35095516916` produced `sha256:ce7d6b789f3a93402ff4313dd2adb25b310f70557a42f56d2daccc6364bf047c`; production container readback shows that exact digest healthy, PatchMon 4/4 ready, FreeLLM 7 ready, OpenRouter ready, PostgreSQL canary=1 and A2A correlation canary verified.
Learned: Browser-local run identity cannot survive reload; copying Node package launchers across image stages can dereference relative shims and break them; visual mobile fixes must preserve the approved ocular geometry contract.
Open: The dedicated Agent-Zero canary control-plane still reports an unresolved prior-submit/receipt gap even though the separate live A2A correlation canary succeeds; final Memory-appended head must be exact-head CI/runtime revalidated before merge.
Next safe step: Re-run all exact-head gates, publish/deploy this final Memory head immutably, repeat PatchMon/runtime readback, then request the explicit merge step without automatic merge.

### 2026-09-16 — Bounded Agent Zero diagnostic failure staging (#1980)
Status: CI_VERIFIED; exact merged-revision runtime retry pending.
Task: Make the remaining dedicated Agent Zero diagnostic gap causally inspectable after #1978 reached revision-equal production.
Decisions: Preserve only strict uppercase internal failure-family identifiers plus fixed diagnostic stages; keep arbitrary exception text, subprocess stderr, URLs, response bodies, headers and secrets suppressed; do not change A2A execution or mutation behavior.
Touched surfaces: `tools/sovereign-chatgpt-mcp/agent_zero_diagnostics.py` and its focused regressions.
Evidence: Pre-read completed before integration; #1978 merged to `2e4681f9b1043b4f9329544d5bdbe581ce47c438`; backend runs exact digest `sha256:9eed65ee2a1da33cabdfcd1b348c3e318c37dac196000313f646be332e79d05d`; MCP self-update aligned the control plane to the same revision with digest `sha256:c3f876b84e6396df54217dbb55230f15c09da6eea72d72cd0b9c598a82dc6c5e`; the generic diagnostic failure reproduced after alignment while the separate A2A correlation canary remained verified. PR #1980 pre-Memory head `39a6e6cf4158199007ab2463bcf9d5c351054fa0` passed all exact-head checks; focused local evidence: 26 diagnostic tests, 22 broker tests and 3 backend-release/A2A tests passed, plus `git diff --check` and CODEOWNERS coverage.
Learned: A secret-safe diagnostic that collapses every bounded internal exception into one generic family destroys causal value; stage plus allowlisted-shaped family retains observability without exposing protected details.
Open: This patch improves diagnosis only; it does not claim the underlying dedicated Agent Zero diagnostic path fixed.
Next safe step: Re-run exact-head gates on this Memory-appended head, then merge only with explicit Owner approval; after exact merged-revision MCP rollout, repeat `agent_zero_backend_diagnostics` and repair only the newly proven failure family if one remains.

### 2026-09-16 — Agent Zero framework-interpreter diagnostic repair
Status: SOURCE_REGRESSION_VERIFIED; Draft-PR CI and live runtime proof pending.
Task: Repair the exact `DIAGNOSTIC_PROCESS_FAILED` reproduced at `probe-agent-zero-runtime` after #1980 made the failure stage observable.
Decisions: Execute the read-only Agent Zero inventory with the fixed framework interpreter `/opt/venv-a0/bin/python` rather than ambient `python`; require at least one observed `run_ui.py` process to resolve to that same executable before treating package metadata as diagnostic evidence; leave backend/A2A mutation paths unchanged.
Touched surfaces: `tools/sovereign-chatgpt-mcp/agent_zero_diagnostics.py` and focused diagnostic regressions.
Evidence: Memory pre-read occurred before this block; exact live baseline is `main@37a126eeca07b1698505efe087e10cd5028fdd51`, MCP `sha256:8e4d16787865dfda36909fdc4eab20e1e258826ad65c221c5d2df680b7a12cc0`, backend `sha256:67740c2081f7e02aaf83837741bef1ea76867fe15645ec201664e3bb6b34de8d`; dedicated diagnostic reproduced `DIAGNOSTIC_PROCESS_FAILED` at `probe-agent-zero-runtime` while Agent Zero and general A2A remained healthy. Focused checks passed: 27 diagnostic, 22 broker, 19 install-contract and 3 backend-release/A2A tests plus `git diff --check`; CODEOWNERS covers both changed paths.
Learned: Agent Zero activates a dedicated framework venv for `run_ui.py`; a fresh `docker exec` does not inherit shell activation, so an ambient interpreter is not valid evidence about the running framework. Matching the probe executable to the observed server process closes that attribution gap.
Open: Source tests cannot prove the live Agent Zero container accepts this interpreter path; exact-head CI, immutable MCP rollout and a fresh `agent_zero_backend_diagnostics` readback are still required.
Next safe step: Create one Draft PR, require terminal exact-head gates, and request explicit Owner merge approval only if green; after merge/self-update rerun the dedicated live diagnostic and stop on any new failure family.

### 2026-09-16 — Agent Zero unknown-submit quarantine recovery
Status: SOURCE_REGRESSION_VERIFIED; exact-head CI and live recovery pending.
Task: Remove the permanent global Canary blockade caused by an old `AGENT_ZERO_CANARY_UNRESOLVED_PRIOR_SUBMIT` without deleting evidence or blindly repeating the unknown submit.
Decisions: Keep the original fsync receipt unchanged; the same operation can never call `message/send` again. A new owner-approved Canary may quarantine an older unknown receipt only when it has no Task-ID and its bound Backend revision/image differs from the current exact release. Quarantine is a separate root-only `0600` receipt that explicitly preserves the unknown outcome. Any receipt with a Task-ID remains poll-only and continues to block new submits until terminal readback.
Touched surfaces: Agent Zero diagnostic/canary runtime, focused MCP regressions, MCP operator documentation.
Evidence: Pre-read completed before integration on `main@5eee8e9bcd6e039732651722909eb114c1fdcf03`; live dedicated Canary reproduced `AGENT_ZERO_CANARY_UNRESOLVED_PRIOR_SUBMIT` while `agent_zero_backend_diagnostics` completed and generic A2A correlation remained verified. Focused checks passed: 29 diagnostic tests, 22 broker tests, 19 install-contract tests, 3 backend-release/A2A tests and `git diff --check`; CODEOWNERS covers all touched MCP paths. Requested Wolfram and SciSpace plugin calls were attempted but the current conversation boundary returned `FORBIDDEN`, so no external research result is counted as evidence.
Learned: An unknown external-operation outcome and permission to run a later release-health Canary are distinct truths. Preserving the first as permanently unknown does not require letting it hold every future release hostage, provided the old operation is never replayed and known Task-IDs remain reconcilable instead of quarantined.
Open: Source tests cannot identify the live stale receipt until this MCP revision is installed. Exact-head CI, immutable MCP rollout, then one fresh dedicated Canary must prove whether the live receipt is safely quarantined or exposes a Task-ID that must be polled.
Next safe step: Create one Draft PR, require terminal exact-head gates, request explicit Owner merge approval only if green, self-update exact merged main, then rerun the dedicated Canary without deleting any historical receipt.

### 2026-09-16 — MCP Neuro import gate de-duplication after #1982 rollout
Status: SOURCE_REGRESSION_VERIFIED; exact-head CI and merged-runtime retry pending.
Task: Repair the #1982 MCP self-update blocker that rolled back at `verify_runtime_import_contracts` / `phase=neuro_imports` before the stronger isolated Neuro deployment canary could run.
Decisions: Keep the import-only probe advisory/non-terminal; retain the isolated Neuro runtime canary as the hard runtime authority because it exercises all five registered Neuro/Teaching tools with isolated state and bounded phase/error diagnostics. Add a built-image import gate to the MCP validator so source-level Python success cannot stand in for the immutable image runtime.
Touched surfaces: MCP main workflow, VPS installer runtime import sequence, installer contract regressions.
Evidence: Pre-read completed on `main@365e94ca1338f70d86b3efdc98d02d1cfd02768a`; exact backend rollout is healthy at `sha256:ea118c7f23b80d10ce67d65c7a8e5b2e1e8375628aaa6a87e4581aa6049a5cd3`, while the MCP self-update rolled back to healthy predecessor digest `sha256:b1d589c15632af8d0b8604b3759a9ed0820e18331f185154356d0e6690aa3477` after the redundant import-only Neuro gate failed. Focused checks: 20 install-contract tests and 9 Neuro deployment-install tests passed; workflow schema diagnostics clear; `git diff --check` and CODEOWNERS coverage passed.
Learned: A weak duplicate gate can suppress the evidence from a stronger downstream canary. Immutable-image imports must be exercised inside the built image, and production runtime failures should be decided by the richer canary that preserves bounded causal diagnostics.
Open: Source evidence does not prove the new exact-head image installs; exact-head CI, merge approval, immutable MCP self-update and the isolated live Neuro canary must pass before returning to the dedicated Agent Zero quarantine canary.
Next safe step: Create one Draft PR, require terminal exact-head gates, merge only with explicit Owner approval, self-update exact merged main, and then rerun the dedicated Agent Zero canary without altering historical receipts.

### 2026-09-17 — Stale Draft-PR consolidation and external URL hardening (#1986)
Status: SOURCE_INTEGRATION_VERIFIED; final Memory-head CI and merge approval pending.
Task: Work through the remaining open Sovereign Draft PRs without regressively merging stale branches, while preserving useful current-main security changes.
Decisions: Close empty, generated-evidence-only, obsolete-UI, superseded backend/Agent-Zero and unbenchmarked performance-only drafts rather than merging them. Port the useful #1975 credential-label redaction onto current main. Re-derive #1985's HTTPS-only external-navigation intent on current main because exact PR materialization was unavailable, using the existing `safeHttpsUrl` contract before checkout/docs/Draft-PR `window.open` calls. Keep generated security reports and old runtime code out of the consolidation.
Touched surfaces: `src/shared/utils/crypto.ts`, `src/shared/utils/crypto.test.ts`, `src/features/billing/PaywallModal.tsx`, `src/features/product/components/UserKeyManager.tsx`, `src/features/product/containers/BuilderContainer.tsx`; GitHub lifecycle for #1965, #1972-#1977, #1979, #1984 and #1985.
Evidence: Memory pre-read completed on `main@bdfc492e57cbe66cef8a7543629b5a288d1f4ca0`; #1975 exact source delta was materialized and reviewed before porting; #1985 changed-path/readback and all exact-head checks were green before closure, while direct materialization failed closed and therefore no unverified file bytes were imported. PR #1986 pre-Memory head `f27e9e6d792fed6692297147ecff99cbc6dfbbbc`; local `git diff --check` passed; CODEOWNERS covers the ported crypto paths; the latest Draft-PR update reported zero parallel drafts after the stale set was closed. Completed #1986 checks observed so far are green; Release Gate remained in progress at this entry.
Learned: Zero-open-PR cleanup is safer when useful intent is reapplied onto exact current main and stale generated/performance branches are closed instead of merged wholesale. Security intent can be re-derived from current contracts when a foreign branch cannot be materialized, but that must be stated explicitly rather than pretending the original patch bytes were reviewed.
Open: Final exact-head checks on the Memory-appended #1986 head remain required. The separate Agent Zero known-task poll gap (`AGENT_ZERO_CANARY_RUNTIME_CHANGED` for an old receipt with a real Task-ID) is not part of this consolidation and remains a distinct runtime repair.
Next safe step: Re-run all exact-head gates on #1986 after this entry, merge only with explicit Owner approval, then continue the known-task cross-release poll repair without resubmitting the old Agent Zero operation.

### 2026-09-17 — Agent Zero known-task cross-release poll repair
Status: SOURCE_REGRESSION_VERIFIED; exact-head CI and merged-runtime proof pending.
Task: Resolve the dedicated Canary deadlock where a historical receipt has a real Agent Zero Task-ID but its submit binding belongs to an older Backend release.
Decisions: Keep the original submit `binding` immutable and keep same-operation submit replay fail-closed across release changes. Permit only `action=poll` across Backend revisions when a Task-ID exists and the exact Agent Zero container identity still matches the original submit binding; record the current readback runtime separately as `pollBinding`. If Agent Zero itself changed, fail closed with `AGENT_ZERO_CANARY_AGENT_ZERO_RUNTIME_CHANGED`. Never resubmit the historical operation.
Touched surfaces: `tools/sovereign-chatgpt-mcp/agent_zero_diagnostics.py` and focused diagnostic regressions.
Evidence: Memory pre-read completed on `main@6ecaba0fd33f2903182dc150c6f7ebea5c38ab83`. The preceding exact runtime at `bdfc492e57cbe66cef8a7543629b5a288d1f4ca0` had MCP digest `sha256:b27a0519f3541b5496b33c43248624117c4f223204deeb23a5848e827f3b4527`, Backend digest `sha256:950dd37a8e8cd4ee34055bd2d8027585fb7aed66688fc98351c352a67a5d8399`, completed Agent Zero diagnostics, and one persisted operation `0c9821b2b2364097bccd54c8407c474e` with a verified Task-ID/state `submitted`; polling it reproduced `AGENT_ZERO_CANARY_RUNTIME_CHANGED` without resubmit. Focused source checks after the repair: 30 Agent Zero diagnostic tests and 22 broker tests passed; `git diff --check` passed; CODEOWNERS covers both changed MCP paths.
Learned: Backend release provenance and executor task identity are distinct. A known Task-ID may be read back through a newer exact Backend without rewriting submit provenance, but only while the Agent Zero execution identity remains the same.
Open: Source regressions do not prove the historical live task can still be read from Agent Zero. Exact-head CI, explicit merge approval, immutable MCP rollout, then a poll of the original operation must decide terminal state before any fresh dedicated Canary submit.
Next safe step: Create one Draft PR, require terminal exact-head gates, and request explicit Owner merge approval only if green; after merge/self-update poll `0c9821b2b2364097bccd54c8407c474e` first and never resubmit it.

### 2026-09-17 — Ampel accessibility rebase onto exact current main
Status: SOURCE_INTEGRATION_VERIFIED; exact-head CI and merge approval pending.
Task: Preserve the useful Ampel accessibility change after #1988 advanced `main`, without merging the now-stale #1989 head.
Decisions: Re-materialize only the reviewed `Ampel.tsx` and focused accessibility regression from #1989 onto exact `main@f832c29fc38b82126433e55190bfbb78a6a78809`; do not import the stale branch Memory entry or any unrelated files. Keep `role=status` plus a status-specific accessible name on the wrapper and hide duplicate visual dots/text from assistive technology.
Touched surfaces: `src/features/product/components/Ampel.tsx`, `src/features/product/components/PaletteEnhancements.palette.test.tsx`.
Evidence: Memory pre-read completed before integration; #1989 had terminal CI with 27 checks, 0 failures, but its base had advanced from `6ecaba0f...` to `f832c29f...`; exact source paths were materialized from #1989 head `0757b01ee94399a6602cb792b1cce144aced2a71` onto current main without checking out the foreign branch. Repository diff shows only 31 insertions across the two intended files; CODEOWNERS coverage is complete. Node-dependent validation is delegated to GitHub Actions per repository policy.
Learned: A fully green PR can still become non-mergeable by policy once `main` advances. Reapplying the exact reviewed source delta onto the new main preserves the useful change without violating revision-equality rules.
Open: The new exact-current-main Draft PR still needs terminal GitHub Actions before merge; #1989 should remain superseded rather than merged stale.
Next safe step: Publish one replacement Draft PR, close #1989 as superseded, require terminal exact-head CI, then merge only under the standing Owner approval for zero-open-PR cleanup.

### 2026-09-17 — Agent Zero repository-submit HTTP decoupling
Status: SOURCE_REGRESSION_VERIFIED; Draft-PR CI and deployed UI proof pending.
Task: Remove the live 504/60-second Frontend failure caused by Sovereign synchronously waiting for Agent Zero task acceptance inside `/api/user/agent/repository/run`.
Decisions: Persist a deterministic `pending:submit` ref and return from the user request without Agent Zero transport; let only the server-owned reconciler CAS-claim and perform the initial A2A submit; keep unknown submit outcomes fail-closed/no-resubmit and bound the nonblocking A2A acknowledgement to 30 s.
Touched surfaces: Agent Zero A2A/repository-execution canonical+shipping mirrors and focused regressions.
Evidence: Pre-read completed on `main@0fb8045f648dac351fdf4fb5a5bc8c7476257f43`, deployed backend digest `sha256:ed39ef9502d6bba529e0a892f0aa7af364833a79149d78870d6e400d1ad3822e`; live DB showed the latest blocked repository job spanning 09:35:47→09:50:51 with `AGENT_ZERO_A2A_SUBMIT_OUTCOME_UNKNOWN`, matching the old 900-s submit timeout. Dedicated A2A poll completed on the existing known Task-ID without resubmit; diagnostics proved the current backend uses the real Agent Zero URL/key path, and historical live jobs prove shared-workspace mutation/Draft-PR creation. Focused regressions: 23 repository-execution + 6 A2A + 4 single-A2A-contract tests passed; canonical/shipping mirror mismatch=0.
Learned: HTTP 202 existed only after a still-synchronous `requests.post`; `blocking:false` at Agent Zero does not make Sovereign's caller asynchronous. The current root cause is initial-submit ownership, not localhost networking, missing workspace mount or Agent Zero GitHub-token guessing.
Open: Full Flask-backed route suite could not run in the isolated local checker because Flask is absent there; exact-head GitHub Agent Backend/Release lanes and a revision-equal deployed Frontend→pending→A2A→workspace→Draft-PR readback remain required.
Next safe step: Create one Draft PR, require terminal exact-head CI, then merge/deploy only under explicit Owner approval and verify PatchMon/runtime revision equality plus one fresh real UI Draft-PR run.

### 2026-09-18 — Public portfolio positioning
Status: SOURCE_AND_CI_VERIFIED; final Memory-head CI and merge pending.
Task: Improve the public README first view without changing Sovereign product/runtime truth.
Decisions: Keep Sovereign explicitly separate as the agent-infrastructure/operational-assurance line; link Aurion, ProofFleet, ARE Agent Studio, N+1 and WASD only as portfolio context; add no unsupported metrics or deployment claims.
Touched surfaces: `README.md`.
Evidence: Memory pre-read completed; local `git diff --check` passed; PR #1997 pre-Memory head `9762674953c7ee32917498271a9321d72f241ae8` changed only `README.md`; Revision Guardian Evidence, Revision Guardian, Release Gate, Agent Runtime Tests, continuity-ledger and integration-plan-lane-gate all completed successfully on that head.
Learned: Public readability can improve without weakening evidence boundaries when portfolio context is kept distinct from runtime truth.
Open: This append changes the PR head, so exact-head CI must be read again before merge.
Next safe step: Publish this single Memory entry, require terminal checks on the new exact head, then merge under Owner approval and read back `main`.


### 2026-09-18 — Agent Zero shared-workspace host mount repair
Status: SOURCE_PATCHED; exact-head CI and target-system runtime proof pending.
Task: Repair the repeated protected Five-Path Draft-PR failure after run `35340120654` attempt 2 reached a real Agent Zero task and closeout claim but still exposed zero changed files.
Decisions: Make `/opt/sovereign-agent-workspaces` the single host truth and bind it read-write into Agent Zero at `/a0/sovereign-workspaces`; the coordinated release reconciler may recreate only the existing Compose-managed Agent Zero service through its observed Compose project/config identity, with `--no-build --pull never`, then require Docker mount readback before release success. Keep Draft-PR publication behind explicit user consent and project the bounded final repository event stage instead of raw blocker text.
Touched surfaces: coordinated release reconciler, Agent Zero diagnostics/canary mount gate, live Five-Path runtime observation, focused regressions.
Evidence: Memory pre-read completed; Five-Path attempt 2 artifact `10550596042` / SHA-256 `ed7a156a61c89ce37d1f78d71585dcdeabf5de3f53e6c6b89120457dd7451e3e` records job `agent-6334c87d50144bfcbcf1d0d869bbf0d8`, Agent Zero task `ffbd456a-b978-4c07-a0b1-8f4b543d987c`, a real closeout claim and final blocked state with `changedFileCount=0`; changing Agent Zero's default working directory alone did not alter this result.
Learned: A matching path string inside Agent Zero is not shared filesystem authority; the Docker bind mount itself must be revision-independent host truth and independently read back.
Open: Exact-head CI, coordinated release host mutation/readback, Agent Zero mount diagnostics and a fresh protected 5/5 Draft-PR run remain required before claiming production-green.
Next safe step: Open one Draft PR, require terminal exact-head gates, merge only under Owner approval, let the coordinated main release install/read back the host mount, then rerun the protected Five-Path lane and require five GitHub-verified Draft PRs.


### 2026-09-18 — Agent Zero mount-release fixture repair
Status: SOURCE_PATCHED; exact-head CI pending.
Task: Repair the post-merge MCP validation failure without weakening the new Agent Zero shared-workspace mount gate, and close the CI gap that let the full MCP suite run only after merge.
Decisions: Keep the production mount preflight unchanged; make the legacy unexpected-runtime-readback fixture satisfy the verified no-op mount boundary so it still reaches the intentionally injected `OSError`; run the read-only MCP validator on pull requests while keeping image publication and VPS effects hard-gated to `push/main` or explicit main-only dispatch.
Touched surfaces: coordinated-release fixture, MCP workflow trigger, MCP CI safety regression.
Evidence: Memory pre-read completed on `main@18cd4baefeb256da0a4ea9b1794738e529d6ff94`; MCP run `35353879350` compiled all changed Python and passed 1053 tests with exactly one fixture failure, `test_unexpected_runtime_readback_failure_stays_redacted_and_retains_mutation`; bounded log artifact `10550429792` SHA-256 `46c7b2e8788068e37cad27340b24cca06a7c2af5267b8c2f1b725ec559a46c41`. Coordinated release `35353879180` stopped before target-system mutation because the exact-revision MCP image was not published.
Learned: Introducing an earlier fail-closed preflight changes the prerequisites of tests that intentionally inject later-stage failures; those fixtures must satisfy the earlier boundary rather than bypass or remove it. A release-critical validator that runs only after merge leaves an avoidable evidence gap, so the same non-mutating suite must execute on the PR head.
Open: Exact-head PR gates including the full MCP validator, a successful main MCP image, coordinated target-system receipt, mount readback, and fresh protected Five-Path proof remain required.
Next safe step: Require terminal exact-head PR and MCP-validator evidence, merge under Owner approval only when green, then let the main MCP/coordinated release rerun the real host-mount path.


### 2026-09-18 — Path-scoped repository closeout regression
Status: SOURCE_PATCHED; exact-head CI and deployed Five-Path proof pending.
Task: Repair the post-mount Five-Path blocker after Agent Zero began reaching real shared-workspace closeout but the README-only mutation was blocked by an unavailable global frontend regression environment.
Decisions: Keep code changes on the existing Janitor-selected project regression path; for documentation-only changes limited to allowlisted root docs, `docs/**` or `.github/**`, run a bounded UTF-8/document-structure regression after the existing full diff, `git diff --check` and Janitor gates. README.md additionally must preserve its first Markdown heading. Do not install dependencies in Agent Zero and do not weaken Draft-PR consent.
Touched surfaces: canonical+shipping `repository_execution.py` and focused repository-execution regressions.
Evidence: Memory pre-read completed on `main@b430384661b596cf79e06c82fac06ed756009865`; protected Five-Path run `35396640026` artifact `10567713173` / SHA-256 `358bcf766a9557ade1a9b20d5858b4dfc10706b89b4f398eb8ba988b9a6374c3` records a real Agent Zero task `4c67b5a7-f849-4d1d-8602-f4b3003fd7ca`, closeout claim, and final `repository_closeout_regression_blocked`, proving the mount/git-status/diff/Janitor boundary was crossed. The backend image carries Node/pnpm but no project node_modules and no pytest dependency, so a global `pnpm run test` is not a valid invariant for a README-only workspace.
Learned: Shared-workspace mutation and regression-environment provisioning are separate truth boundaries; a docs-only change needs a deterministic docs regression, while code changes must continue to require their real project test path.
Open: Exact-head CI, immutable backend deployment, runtime revision/digest readback and a fresh protected 5/5 Draft-PR run remain required.
Next safe step: Publish this Draft PR, require terminal exact-head gates, merge only under Owner approval, deploy the exact merged backend image, then rerun the protected Five-Path and require five GitHub-verified Draft PRs.


### 2026-09-19 — Reload must not adopt pre-A2A zombie repository jobs
Status: SOURCE_PATCHED; exact-head CI pending.
Task: Repair the live frontend reload state that restored an old repository job as executing and locked the mission composer even though the job never reached a valid Agent Zero A2A binding.
Decisions: Auto-restore only non-terminal repository jobs with a real workspace ID and persisted `agent-zero-a2a:*` external binding; skip pre-A2A clones and terminal history instead of treating them as the current execution. Preserve authenticated backend readback and never blind-resubmit on reload.
Touched surfaces: vNext repository-bound production adapter and focused restore regressions.
Evidence: Memory pre-read completed on `main@9e9782f858c53c4bcd2fdd109789a39be1379f72`. The 2026-09-19 mobile live recording shows restored job `agent-1689030d8391402894bf16bfa7087a73` stuck as `RUNNING · repository-single-a2a`, while visible runtime evidence stops at `agent_job_created → workspace_created → repo_clone_completed`; Workspace shows 0 changed files / revision unverified and the composer is disabled with “Mission locked while the persisted run is executing…”.
Learned: A persisted `running` label alone is not resumable execution truth. Reload adoption must require the causal workspace + A2A binding that proves the job crossed repository provisioning into the current execution protocol.
Open: Exact-head frontend/release CI and deployed reload readback remain required before calling the production UI repaired.
Next safe step: Require green exact-head gates, merge under Owner approval, deploy/read back the exact revision, then reload the authenticated production UI and confirm the stale job no longer locks the composer.


### 2026-09-19 — Repository execution is Agent-Zero-only
Status: SOURCE_PATCHED; final exact-head CI/deployed smoke pending.
Task: Remove the mixed executor boundary where Sovereign repository missions could acquire GitHub OAuth/session authority, clone inside Sovereign, or enter cognitive-swarm/controller billing paths instead of the canonical Agent Zero A2A executor.
Decisions: Repository execution is now Frontend → persisted Sovereign job → exactly one Agent Zero A2A task → Agent-Zero-owned repository access/checkout → shared workspace mutation. Sovereign GitHub credentials are rejected on execution and remain separate for readback/publication only. Generic job/toolchain and cognitive-swarm repository mutation paths fail closed; controller repository execution bypasses LLM/billing resolution and delegates directly to the canonical A2A route. Draft-card confirmation, direct-patch fallback, Launcher Executor and write presets no longer require GitHub Write before execution; GitHub Publish remains visible but informational until the separate publication action. Canonical/shipping backend mirrors remain byte-equal.
Evidence: Memory pre-read completed on `main@1ecde15912c732349732e2f823142bbcf6b47fb2`. Wolfram reachability model verified `GitHubOAuthCanReachExecuteRepository=False`, `AgentZeroCanReachExecuteRepository=True`, with the intended path `FrontendMission → BackendJob → AgentZeroA2A → ExecuteRepository`. PR #2011 exact-head backend and MCP full suites reached green during repair; Release Verification reduced from historical OAuth/Swarm contract failures to only obsolete frontend OAuth-gate expectations, which were replaced by execution-without-publication-authority regressions before this final Memory update.
Learned: Authentication/readback/publication authority and execution authority must be structurally separate at every UI and backend entry point. A GitHub credential available to a session must never become an implicit repository executor or prerequisite for starting an Agent Zero mission.
Open: Final exact-head gates after this final Memory update, merge, immutable production release/readback, and deployed Sovereign UI → Agent Zero smoke creating one empty root `testfile` without Draft PR remain required.
Next safe step: Freeze this head, require all exact-head gates green, merge under Owner approval, then verify production revision/digest and run the deployed UI testfile smoke with zero GitHub-OAuth execution dispatch.

### 2026-09-19 — Agent-Zero-only resume fallback closure
Status: SOURCE_PATCHED; exact-head CI and deployed runtime proof pending.
Task: Close the hidden post-#2011 repository-execution fallback that could reconstruct repository Swarm tools when a persisted run with a repository job was resumed.
Decisions: Repository-backed resume now fails closed before billing/model resolution in both Cognitive Swarm and Controller Board; `execute_persisted_swarm` rejects any repository tool factory/summary/toolset or repository job; internal free-agent repository toolsets are rejected; the residual `github_access_token=None` coupling was removed from canonical repository start. Canonical/shipping execution mirrors remain byte-equal.
Evidence: Started from exact `main@89e5303ec81b2e8091b0b5be413c04737b568f4e`. The merged source still contained active `create_repository_swarm_tasks(...)` resume paths in `cognitive_swarm_routes.py` and `controller_board.py`; targeted isolated checks before publication passed 4/4 Agent-Zero-only contract tests and 20/20 controller-board contract tests. The isolated runner lacked Flask for the full cognitive-swarm suite, so exact-head GitHub Agent Backend CI remains authoritative for that regression.
Learned: Start-path exclusivity is insufficient when resume/recovery code can reconstruct mutation authority from a persisted repository job; execution authority must stay exclusive across start, resume, recovery and internal-call boundaries.
Open: Exact-head CI, merge readback, immutable Backend revision/digest, PatchMon/Fleet health and the deployed UI → persisted job → exactly one Agent Zero A2A → empty root `testfile` smoke remain required.
Next safe step: Require terminal exact-head gates, merge only if green, then prove the exact merged Backend image and run the no-OAuth/no-Swarm/no-billing production smoke.

### 2026-09-19 — Agent-Zero-only production smoke lane
Status: SOURCE_AND_CI_VERIFIED; deployed smoke pending.
Task: Add a production-only proof for deployed UI → persisted repository job → exactly one Agent Zero A2A task → shared workspace → empty root `testfile`, with no OAuth/Swarm/billing/Draft-PR execution fallback.
Decisions: Use an opt-in `workflow_dispatch` lane with `contents: read`, no GitHub token or publication step; bind backend `/health` to exact revision/digest; verify `testfile` through the existing job-owned file and git-status readbacks.
Evidence: Memory pre-read on `main@5d23e0f0274e33140cc35e88aca0a7fefeb63109`; production backend `sha256:b6e7cafc8bae27f391a0b9397769cab9283ea9dec68a184bd41378beb0b462df` and Agent Zero healthy with RW shared-workspace mount. PR #2016 pre-Memory head `97c6ae14148c796872028d667d613581a4b10597`: Agent Backend 1305 passed/1 skipped, Revision Guardian, Boundary Ledger, Continuity, Integration Plan, MCP validator and Release Verification all succeeded.
Learned: The existing job-owned FileReadTool plus git-status already proves regular-file identity, zero bytes, empty SHA-256 and uncommitted state; no new runtime readback API or GitHub execution authority is needed.
Open: This Memory append changes the PR head; exact-head gates, merge/deploy revision+digest readback and the real dispatched production smoke are still required.
Next safe step: Require terminal checks on the new exact head, merge only if green, deploy/read back that exact revision and dispatch the smoke.


### 2026-09-19 — Production smoke canonical UI route correction
Status: SOURCE_PATCHED; exact-head CI and redispatch pending.
Task: Repair the first real Agent-Zero-only production smoke after it failed before repository execution because the workflow targeted the callback/rescue host instead of the canonical deployed user app.
Decisions: Bind the smoke UI to `https://sovereign-backend.arelorian.de/app/`; keep `chat.arelorian.de` out of the workflow execution surface; preserve the existing read-only workflow permissions and all OAuth/Swarm/billing/Draft-PR negative assertions.
Evidence: Memory pre-read completed on `main@01ddd09863e958c4b4bc8d55c6adee376059e0c9`. Production release is verified at Backend `sha256:2f7079f691e15262dc133b42e95d9e98eb6225ee6e4a2c50cd1863205a9b036b`, MCP `sha256:f77aef81dcd16c6d41894da7a2cdd1f83122565d7aeeaf47dcd4fe4933a6c0a5`, runtime receipt `217fccd5352997b523c35fe5a953abdb4c6f74bcd3931af923d580730be709c2`. Smoke run `35471558556` failed causally with `DEPLOYED_UI_HTTP_404` before any repository/A2A action. The live backend source owns `/app/` as the canonical user-app route and `docs/GITHUB_OAUTH_SETUP.md` names that URL as the productive frontend. Focused contract 3/3, `git diff --check`, backend compile and workflow schema diagnostics pass after the correction.
Learned: OAuth callback/rescue origins are not interchangeable with the product UI truth boundary; production smoke must bind to the route actually serving the revision-stamped user artifact.
Open: Exact-head GitHub gates, merge/deploy readback for the correction and a fresh production smoke still remain before final E2E verification.
Next safe step: Publish one Draft PR, require exact-head terminal green, merge under Owner approval, verify the resulting production revision/digest, then redispatch the same smoke and read its artifact to terminal.


### 2026-09-20 — Agent Zero observation, CAG order and abort feedback
Status: IMPLEMENTED_IN_REPOSITORY; CI and production verification pending.
Task: Investigate the owner's stalled-video job and restore the compact route control and centered white eye while retaining Agent Zero as the sole GitHub executor.
Evidence: Exact base/runtime `ddecf91c8bffb9a72db71917c404f26e17faa505`, backend image `sha256:fb29f55f2731c73214131cab970449658d0e4ce12152c6165d80c9fa84a968f4`. Job `agent-6adc254dd9e54e85baa660ef2011c18c` reached `repository_closeout_regression_blocked` at 15:39:19Z because the workspace lacked node_modules. The observed access-delegation/contract-binding order contradicted the CAG invariant, creating a verified-but-false state-transition incident outside the active readback-only repair grant. Frontend Abort threw before HTTP; backend correctly refused to claim an unproven A2A stop.
Changes: Persist throttled task observations without resetting the stall clock; preserve observed files/diff before regression; correct the CAG order and exclude polling noise; surface readback/abort failures; remove phase-derived percentages; restore the white eye and compact single-agent selector. Three canonical/shipping mirrors remain byte-equal. Added a bounded, pinned Paramiko routing probe with interactive password input and no secret output.
Validation: 102 focused backend tests passed; two filesystem ownership tests also fail on the unchanged base in this local environment and require CI. Python compile and git diff check passed. Frontend behavior tests await GitHub Actions.
Open: Production workspace dependency provisioning, verified Agent Zero task cancellation and per-task Low/Free–Medium/Paid–High/Paid binding remain unresolved. Existing backend Free/Paid providers are configured, but the installed Agent Zero model configuration/source is not yet observed. Owner-authorized SSH was unreachable before authentication. Paid options stay explicitly unavailable; no authority, billing, runtime, merge or deployment mutation was performed.

### 2026-09-21 — Deadline frontend/closeout hardening
Change: Replaced the vNEXT header eye with a deterministic 3D white-eye/black-pupil design and made repository closeout bootstrap missing Node dependencies only from an exact lockfile; the canonical Sovereign origin may use its checked-in pnpm build policy, while other repositories keep lifecycle scripts disabled.
Learned: The proven completion blocker was not READY_TO_PUBLISH polling but the clean Agent-Zero workspace reaching Sovereign closeout without node_modules; provider timeouts remain a separate runtime risk and are not disguised by this patch.
Evidence: Pre-memory head `f2b3de5ca55e436da9c4db96a7bad2350ec42edd` passed Release Verification 35614791421, Sovereign Agent Backend 35614791861, Sovereign ChatGPT MCP 35614791402, Integration Plan 35614791399, Continuity 35614791409 and Boundary Drift 35614791537; canonical/shipping TestTool copies are byte-identical. This append changes the head, so exact-head gates remain required before merge.


### 2026-09-21 — Agent Zero live-control truth repair
Change: Added exact A2A `tasks/cancel` confirmation, immutable-created-at stall enforcement, suppressed duplicate unchanged `tasks/get` heartbeats, hardened Agent Zero against reusing timed-out terminal sessions, clarified changed-file UI semantics, and replaced the header eye with a visibly distinct deterministic cyber-ocular HUD.
Learned: Live job `agent-33db1102b0c34588a980ea248d7a3a58` was genuinely handed to Agent Zero, but `tasks/get` stayed `submitted` while Agent Zero logs showed the workspace task executing and a terminal `ls` returning no output for 30s; repeated submitted events were noise, not progress.
Evidence: targeted A2A tests 7/7 and repository-execution tests 31/31 pass locally after integrating the monotonic stall fix; PR #2039 Agent Runtime Tests passed on pre-memory head `ce9e2b796a5e80bc368c44a11f24353234b48088`; live DB readback preserved the single task id `5c42f9f0-25c6-4a2a-bff1-54f2eeae5a14` without duplicate submit.


### 2026-09-21 — Release Verification stale UI contract repair
Change: Updated the vNext truth-contract tests to match the merged cyber-ocular geometry and to verify the truthful unavailable-completion message without case-sensitive wording drift.
Learned: Release Verification run 35623545113 failed because two assertions lagged behind intentional UI copy/geometry changes; production behavior was already correct.
Evidence: Pre-memory head `d3e88083a0b913a9134939486e0a589e0100640f` passed Release Verification 35626122857 with frontend-smoke 3791 total / 3789 passed / 0 failed / 2 skipped, plus Runtime Unit Tests, Playwright Smoke Gate and Integration Gate success; Agent Backend 35626122841, MCP 35626122862, Continuity 35626122859 and Integration Plan 35626122855 also passed.

### 2026-09-21 — Open-PR runtime consolidation
Change: Consolidated the live Agent Zero stale-submitted cancellation/workspace-progress repair with the non-contradictory publication-intent prompt and a hard 30-minute repository stall cap; obsolete competing PRs were retired.
Learned: FastA2A `submitted` is not proof of progress, so stale queue state must be bounded while independently observed workspace mutations are preserved; publication wording belongs to Sovereign, not Agent Zero execution.
Evidence: Pre-memory head `c8aba8bc7004238685e3b7de056d5fea94acc6a2` passed Release Verification #5924 (frontend smoke 3789 passed / 0 failed / 2 skipped, Runtime Unit, Playwright and Integration success), Agent Backend #3244, MCP #2392, Continuity #2804, Boundary Drift #1646 and Integration Plan #2297.

### 2026-09-21 — Agent Zero IT-Tools private sidecar
Change: Added digest-pinned IT-Tools as a private managed Compose sidecar and exposed it to Agent Zero only as an optional deterministic developer utility, with no public port or evidence authority.
Learned: IT-Tools is a static browser UI, so a running container alone proves little; verified deployment must additionally prove the real Agent Zero container can reach the internal UI.
Evidence: Pre-memory head `9d78549df383ad63c3bf754d7db6d9b8da4a7306` passed 66/66 focused local regressions plus Release Verification 35636412544, MCP 35636412289, Agent Backend 35636412286, Continuity 35636412253, Boundary Drift 35636412305 and Integration Plan 35636412343; PatchMon runtime was 4/4 healthy. Live sidecar deployment remains unclaimed until the merged exact revision passes the Agent-Zero HTTP canary.

### 2026-09-21 — IT-Tools installer copy repair
Change: Added the missing `IT_TOOLS_TEMPLATE_DIR` bootstrap directory before managed control-plane copy.
Learned: Registering a managed stack is insufficient if its template target directory is not created before the fail-closed atomic installer copy.
Evidence: Self-update of main `8739e61eff8988aa3996da87124f570e33af02d7` failed exactly at `copy_control_plane_file:templates/sovereign-it-tools/docker-compose.yml` and rolled back; after the repair 20 installer + 35 managed-compose tests, backend compile and `git diff --check` pass.

### 2026-09-21 — Wolfram source intelligence lane
Change: Added consent-gated Wolfram CodeParser/CodeInspector/CodeFormatter parse, inspect and format-preview tooling over the existing CAG transport, with source-as-data encoding, 32-KiB input bound, per-call egress approval, structural formatter equivalence, Sovottt MCP exposure and a lane-only 128-KiB normalized-result window while normal CAG remains 4 KiB.
Learned: Static CodeTools evidence is useful only when source egress, parser structure and result-size boundaries are explicit; provider success remains SUCCEEDED_UNVERIFIED and cannot replace repository/runtime truth.
Evidence: Pre-memory head `bf6d2b94b71ea2ff03c68b5610267fc7c942dbf5`; Agent Backend #3261 SUCCESS; MCP #2414 SUCCESS with 1058 passed/12 skipped and live registry contract including `wolfram_source_intelligence`; Release Verification #5942 SUCCESS with frontend smoke 3789 passed/0 failed/2 skipped, 11 Playwright smoke and 90 integration tests; Boundary Ledger #1661, Integration Plan #2313 and Continuity #2820 SUCCESS.

### 2026-09-21 — MCP runner immutable-image recovery
Change: Added an explicit main-only `publish_immutable_mcp` workflow-dispatch recovery mode that publishes/verifies the exact MCP image without implying VPS deployment.
Learned: Manual VPS bootstrap cannot recover a missing MCP publisher if workflow-dispatch can only validate; image publication and deployment need separate bounded recovery stages.
Evidence: Coordinated Release 35640973123 on `6325abbb90288c38197f07d6427d1eb6fd0f545f` failed at exact-revision image-workflow evidence while backend digest `sha256:80771f6ba2d08f4c328a3cb83a34c2b247765b024aabdb0dc8e002cdab67d34b` was verified; 13 bootstrap/deploy + 20 installer tests and `git diff --check` pass after the recovery-path change.


### 2026-09-21 — Agent Zero Causal Progress Lease
Status: SOURCE_REGRESSION_VERIFIED; production runtime proof pending
Änderung: SCPL trennt A2A-Liveness von materieller Git-Progression, persistiert predecessor-/workspace-/taskgebundene Progress-Receipts im bestehenden Event-Store, dedupliziert bereits kreditierte Workspace-Fingerprints und begrenzt Weiterlauf zusätzlich durch eine absolute Deadline; #1525 bleibt alleiniger Worker-Heartbeat-/Fleet-Lease-Owner.
Erkenntnis: Polling/working ist keine Fortschrittsevidence; selbst ein gültiger Progress-Receipt braucht eine atomar serialisierte predecessor chain, und fehlendes Job-Start-Binding muss fail-closed statt durch eine neu startende Deadline behandelt werden.
Evidence: Pre-Memory PR #2055 head `4a77b8c392b60bdee27894940505fc63f7ce3f58`; Agent Backend run 35645339576: 1317 passed, 1 skipped plus N+1 malformed-JSON pass; Boundary Ledger 35645339491, Integration Plan 35645339592 und Continuity 35645339613 success; canonical/shipping blobs für cag_self_healing, causal_progress_lease, job_store und repository_execution identisch. Production bleibt UNVERIFIED, da der verfügbare Runtime/MCP-Readback keinen revisions-/digestverifizierten laufenden Stand lieferte.
Next safe step: Finalen Memory-Head exakt neu prüfen; Draft PR nicht mergen/deployen, bevor Required Checks terminal grün, main weiterhin basegleich und ein späterer revisionsgleicher Agent-Zero/Workspace/PatchMon-Runtime-Readback verfügbar ist.

### 2026-09-21 — SCPL final truth-boundary hardening
Status: SOURCE_REGRESSION_VERIFIED; production runtime proof pending
Änderung: SCPL wurde nach dem ersten grünen Stand fail-closed nachgeschärft: fehlende Git-Evidence bleibt `UNVERIFIED` statt als beobachteter Stillstand zu gelten; terminale/gewechselte Job-Bindings können keine späten Progress-Receipts mehr erzeugen; konkurrierende Reconciler übernehmen nur einen real persistierten neuen Receipt-Head; die vollständige append-only Receipt-Chain wird bounded oldest-first validiert; ein Retry-/Task-ID-Wechsel verlängert die Lease nicht ohne einen neuen autoritativen Git-Workspace-Fingerprint.
Erkenntnis: Fehlende Beobachtbarkeit ist nicht dasselbe wie No-Progress, und neue Executor-Identität ist nicht materieller Fortschritt. Für einen belastbaren Progress-Lease müssen sowohl der aktuelle Workspace-Zustand als auch die gesamte Predecessor-Chain und die noch aktuelle Job-/A2A-Bindung übereinstimmen.
Evidence: Pre-Memory head `f0778ef1378c226a6bd7ba0dd9c4e049205e8836` auf unverändertem `main@e3875a43f530333aad5670bd450b299aa2216a54`; Agent Backend 35649838961, MCP 35649838965, Release Verification 35649838956, Boundary Ledger 35649838951, Integration Plan 35649838945 und Continuity 35649838981 jeweils SUCCESS; Runtime Unit Tests, Web+Android Build, Artifact Smoke, Playwright Smoke und Integration Gate SUCCESS; canonical/shipping Mirrors für causal_progress_lease, job_store, repository_execution und cag_self_healing 4/4 blob-identisch. Amplitude-Projekt 850948 enthält aktuell keine Events, daher wurde keine erfundene SCPL-Telemetrie ergänzt. Production bleibt UNVERIFIED, weil kein revisions-/digestgleicher PatchMon/Docker-Runtime-Readback verfügbar ist.
Next safe step: Memory-Head exact erneut durch alle Required Checks prüfen; Draft PR weder mergen noch deployen, solange Runtime-Parität nicht separat real belegt ist.



### 2026-09-22 — N+1 malformed JSON hardening rebased onto current main
Status: PARTIAL
Task: Carry the reviewed N+1 malformed-JSON hardening from stale PR #2057 onto current main after PR sweep.
Decisions:
- Preserve `request.get_json(force=True, silent=True)` on all three N+1 POST endpoints so non-dictionary JSON reaches the existing typed 400 response instead of an unhandled parser exception.
- Update both canonical backend and mirrored Sovereign backend files; do not weaken the existing payload contract.
Touched surfaces: `backend/n_plus_one/routes.py`, `scripts/sovereign-backend/n_plus_one/routes.py`, existing `backend/tests/test_n1_json_validation.py`.
Evidence: Original PR #2057 had all available CI lanes successful and failed only the mergeability freshness check because its base was stale; current main still contained the vulnerable `force=True` calls, so the narrow patch was reapplied on a fresh current-main branch.
Learned: A stale but clean security fix should be re-derived against current ownership rather than merged through a divergent branch.
Open: Current-main branch needs exact-head CI/runtime readback before merge.
Next safe step: Create a Draft PR, require all checks, then merge only after green exact-head evidence.
### 2026-09-23 — Evidence Flywheel + consent boundary integration
Status: PARTIAL — source patch and Draft PR created; exact-head CI/runtime verification pending
Task: Integrate vendor-neutral evaluation patterns from the supplied skills archive into Sovereign without creating a second runtime, registry, approval system or evidence truth layer.
Decisions: Add the revision-bound Evidence Flywheel skill to agent/runtime surfaces; bind engineering work to real baseline → bounded execution → causal failure analysis → minimal repair → regression/benchmark → independent readback; extend the existing consent pattern with Action Preview, authority/scope binding, causal Action Receipt and asynchronous revocation checks; preserve Agent Zero as the repository executor and do not reintroduce Swarm, awareness-monitor execution or LiteLLM.
Touched surfaces: AGENTS.md; .agents/skills/evidence-flywheel/; tools/sovereign-chatgpt-mcp/skills/sovereign-evidence-flywheel/; existing consent/operational-assurance skills; evidence-flywheel architecture doc; installer contract; regression contract test.
Evidence: Current main baseline 7e1aa5e354807ade245486ae9f4c3bb6ee495e53; Draft PR #2071 head before this Memory append 88f550ea29ab38b77d404a35405b231607e0dd6b; exact-head GitHub Actions were observed running/queued, not green. Supplied archive SHA-256 dbfb60b5e0fbd84c2fbf16c1ae3d527cfb3782e7455d896a9e6749781e5c8787.
Learned: The useful archive contribution is the evaluation discipline itself; Sovereign already owns the necessary architecture, consent, registry, benchmark, CI and readback primitives, so duplicating them would increase drift rather than reduce it.
Open: New Memory append changes the PR head; exact-head CI, runtime identity, PatchMon readback and any merge remain pending.
Next safe step: Re-read this exact branch head, require terminal checks and only then consider the normal Owner/merge gate.


### 2026-09-23 — Evidence Flywheel contract regression repair
Status: PARTIAL — source regression repaired; exact-head revalidation pending
Task: Repair the exact-head MCP gate failure introduced by the Evidence Flywheel integration.
Decisions: Keep the regression test strict and align the canonical/packaged skill wording instead of weakening the assertion.
Touched surfaces: `.agents/skills/evidence-flywheel/SKILL.md`, `tools/sovereign-chatgpt-mcp/skills/sovereign-evidence-flywheel/SKILL.md`.
Evidence: Exact-head `9e9866252e786e2846037c98e52c25b97e28617a` had 1066 passed / 12 skipped / 1 failed; the sole failure was `test_evidence_flywheel_contract_contains_required_boundaries` because `causal failure-family analysis` was absent while the semantically equivalent `failure-family analysis` was present. The failing MCP workflow was `Sovereign ChatGPT MCP` run `35805757831`, job `107006753984`; all other terminal PR #2071 runs were successful, and all five PR #483 runs were successful.
Learned: Contract tests must remain exact enough to protect the intended method, while canonical text should expose the required invariant unambiguously; mirror parity is preserved.
Open: The repair changes the PR head, so no green claim or merge is valid until the new exact head is re-run through all required gates.
Next safe step: Re-read the new PR head, require terminal exact-head CI, then perform the required independent/runtime readbacks before any merge decision.


### 2026-09-23 — Evidence Flywheel mirror-contract regression repair
Status: PARTIAL — source repair committed; exact-head revalidation pending
Task: Repair the second MCP contract regression on PR #2071 without weakening the regression suite.
Decisions: Keep the exact contract assertions; align the canonical and packaged flywheel skills byte-for-byte, expose the required Action Preview wording in both, and use the contract’s required `fake snapshot` invariant rather than removing the guard.
Touched surfaces: `.agents/skills/evidence-flywheel/SKILL.md`; `tools/sovereign-chatgpt-mcp/skills/sovereign-evidence-flywheel/SKILL.md`.
Evidence: Exact-head `58e291a3c56aa2a30f9d2461390ef373b7ca9b09` MCP run `35809701860` failed 2/1067 tests: canonical/runtime mirror parity and the required `fake snapshot` wording. The repair commits are `60acd77522d024af792e38e7937e282fe4dd4441` and `8e2cbfdc3cf8fd1d027f1d6dd13ed9ad1e89a695`; the packaged mirror now uses the canonical content.
Learned: Contract tests are correctly detecting both semantic wording drift and mirror divergence; the right fix is canonical contract alignment, not test relaxation.
Open: The new head still needs terminal exact-head CI and independent runtime/readback evidence before merge.
Next safe step: Re-read the final branch head, require all required gates to finish green, then perform the normal runtime/PatchMon evidence checks before any merge.


### 2026-09-23 — Evidence Flywheel installer boundary readback repair
Status: PARTIAL — post-merge source defect repaired; final main/runtime readback pending
Task: Repair the Evidence Flywheel installer command boundary found by independent post-merge readback.
Decisions: Replace the literal \\n between the Neuro Teaching and Evidence Flywheel installer checks with a real shell command boundary; keep the fail-closed checks intact and do not weaken contracts or tests.
Touched surfaces: `tools/sovereign-chatgpt-mcp/deploy/install-on-vps.sh`; `Memory.md`.
Evidence: Evidence Flywheel integration merged as main commit `9eb27019aeea7b8589814a5cce436f64aba76a8e`. Independent file readback found a literal \\n in the installer. Repair head is `d391adfcfae96483d682ed42603fff08f9aa6765`, PR #2073. Exact-head Required Checks: Continuity 2933, Integration Plan 2426, Agent Backend 3367, Release Verification 6057, Boundary Ledger 1759 and MCP 2540 all SUCCESS.
Learned: Post-merge source readback can expose shell-boundary defects that static integration contracts did not catch; the smallest causal repair is preferable to test relaxation or a second implementation path.
Open: PR #2073 still needs the normal merge gate and post-merge main/runtime readback; no live PatchMon/host runtime claim is made because no remote device was available.
Next safe step: Merge the exact verified head, resolve the new main revision, then repeat installer, CI and applicable runtime identity/readback checks.

### 2026-09-23 — Hostinger sovereign-toolchain dotenv boundary repair
Status: PARTIAL — repository fix prepared; Hostinger update revalidation pending
Task: Remove an unnecessary .env dependency from tools/sovereign-toolchain/docker-compose.yml that can cause Hostinger to reject the project before runtime values are resolved.
Decisions: Keep BROKER_GID and SOVEREIGN_MCP_IMAGE dynamic and immutable in the MCP deployment path; do not commit host-specific values or secrets. The toolchain Compose file contains no references requiring those variables, so the redundant env_file: .env declaration is removed.
Touched surfaces: tools/sovereign-toolchain/docker-compose.yml; tools/sovereign-toolchain/tests/test_compose_contract.py.
Evidence: exact main baseline 5511c638e8ba0384420979692dd63ed7ec1d4b9d; Compose before SHA-256 54e090ca6695ba62c42005d5db174b5e6896e399f5399724fb35eb5cdff6f347; after SHA-256 57ce56a785e40f08c4c3ec5f0648b936b899ee8161c20378cdd9c4f96a30c09a; repository schema diagnostics CLEAR; diff is exactly two deleted env_file lines plus one new regression test.
Learned: Hostinger should not inherit MCP-only environment requirements merely because the toolchain Compose file declares a blanket .env file; host-specific broker/image identity remains owned by the MCP installer and runtime.
Open: New draft PR and exact-head GitHub regression are pending; actual Hostinger revalidation still requires the Hostinger project endpoint/configuration to be reachable.
Next safe step: publish the Draft PR, require terminal CI, then retry the Hostinger update and read back the project state.

### 2026-09-24 — Real Aurion Admin MCP tool-lane integration
Status: PARTIAL — contract/runtime surfaces integrated; authenticated Admin-MCP canary and production activation remain pending
Task: Integrate the existing Aurion Admin MCP as a Sovereign/Sovottt private tool-lane without inventing an API, authority or authentication layer.
Decisions: Reuse the existing HTTPS `/admin-mcp` resource, Aurion's OIDC/JWKS + audience + persisted `role=admin` authority and the three existing scopes; expose the 53 registered Aurion tools through the Sovereign private broker with separate read and write dispatch actions; keep Aurion as final schema/authorization authority; no Keycloak/OAuth/FusionAuth changes and no new public `/admin-*` route.
Touched surfaces: `tools/sovereign-chatgpt-mcp/aurion_admin_mcp_lane.py`, `server.py`, `broker.py`, `command_contract.py`, Docker/install contracts, and regression tests.
Evidence: Uploaded Aurion snapshot fingerprints matched `AURION_ADMIN_MCP_CONTRACT.md`, `server/adminMcp.ts`, `server/adminMcpProtocol.ts`, and `shared/aurionAuthoringContract.ts`; 53-tool registration order and handler mappings captured; Admin-MCP lane tests 11/11 and install contract 21/21; Aurion and MariaDB containers healthy; PatchMon fleet runtime verified; no feature deployment performed.
Learned: Aurion already provides the complete admin authority boundary; Sovereign should remain an adapter/broker lane and must not reproduce Aurion authorization or write logic.
Open: No valid admin OAuth bearer was available for a live privileged `tools/call`; deployed Sovereign MCP still runs revision `5511c638e8ba0384420979692dd63ed7ec1d4b9d` and its immutable digest is not exposed by current readback. Two unrelated baseline suites remain red on fresh main: `test_tool_success_ranking.py` (7 failures) and `test_coordinated_release_reconciler.py` (13 failures).
Next safe step: Review the Draft PR at exact head, obtain authenticated Admin-MCP read/plan canary evidence, then consider deployment/merge only after the normal owner gate.

### 2026-09-24 — Aurion Admin MCP live-count gate final main repair
Status: PARTIAL — exact current-main repair prepared; CI/runtime activation pending
Task: Re-derive the post-merge Aurion Admin MCP live tool-count repair directly from current `main` after the prior PR branch conflicted during synchronization.
Decisions: Preserve the merged 288-tool Private Owner Mode expectation, but make the live FastMCP registry assertion consume `EXPECTED_MCP_TOOL_COUNT` instead of a second hardcoded 258 value; keep 255 for non-owner mode and retain existing Aurion scope/authority boundaries.
Touched surfaces: `tools/sovereign-chatgpt-mcp/deploy/install-on-vps.sh`; `tools/sovereign-chatgpt-mcp/tests/test_neuro_deployment_install_contract.py`; `Memory.md`.
Evidence: Fresh workspace based on `main@1f85621741107e7242841f7a87a91a4da2acd04d`; installer patch SHA `497bd98e7f2a92a28e1d5ddc54d8e39f79e472a10d12800908befeaf151b12db`; focused Aurion lane/install tests remain green on the available runtime; local installer-contract execution is CI-owned because PyYAML installation is disabled in the MCP container.
Learned: The merged installer has two independent live tool-count assertions; both must bind to the same computed expectation or revisionsame activation fails closed.
Open: Publish this clean current-main branch, require terminal exact-head CI, then rerun immutable MCP publish/self-update and verify live revision plus digest.
Next safe step: Create the Draft PR and use GitHub Actions as the authoritative dependency/test environment before any merge.

### 2026-09-24 — Aurion Admin MCP post-merge installer count repair
Status: PARTIAL — source repair verified; post-merge runtime retry pending
Task: Repair the private MCP installer count after the merged Aurion Admin MCP lane caused the revisionsame Self-Update to fail at live tool-surface verification.
Decisions: Keep Aurion disabled by default, but in Private Owner Mode count the existing 258-tool surface plus the 30 default read-only Aurion Admin tools, yielding 288; do not broaden scopes or change Aurion authority.
Touched surfaces: `tools/sovereign-chatgpt-mcp/deploy/install-on-vps.sh`; `tools/sovereign-chatgpt-mcp/tests/test_neuro_deployment_install_contract.py`.
Evidence: Main merge `ad4df69377eecbc5ba46a4a0bb4c0afdaea87e34`; immutable MCP publish and digest verification run `35957957386` SUCCESS; failed Self-Update stage `verify_live_tool_surface_and_widget_domain`; focused regressions 9/9 installer-contract, 11/11 Aurion lane, 21/21 install-contract plus `git diff --check` green after repair.
Learned: Enabling a gated dynamic MCP surface in the installer requires the live expected tool count to follow the actual scope-gated registration, not the pre-integration baseline.
Open: Repair needs a Draft PR and exact-head CI before another merge; Self-Update had rolled back cleanly and the running MCP remained on the prior verified digest.
Next safe step: Publish the narrow repair, require terminal exact-head CI, then rerun the immutable MCP publish/self-update path and read back revision plus digest.

### 2026-09-24 — Aurion Neuro-canary tool-count final repair
Status: PARTIAL — exact current-main source repair verified; Draft PR pending
Task: Remove the remaining stale 258 assumptions from the isolated Neuro deployment canary after the merged Aurion Admin MCP lane expanded the real Private Owner Mode tool surface.
Decisions: Pass `EXPECTED_MCP_TOOL_COUNT` explicitly into the isolated canary and bind both registry-count assertions to it; keep the canary test harness at 258 because it intentionally does not enable the Aurion Admin MCP lane.
Touched surfaces: `tools/sovereign-chatgpt-mcp/deploy/install-on-vps.sh`; `tools/sovereign-chatgpt-mcp/tests/test_neuro_deployment_install_contract.py`; `Memory.md`.
Evidence: Current main before repair `3e362695060069646786bb5c8460948da9e7b79d`; Self-Update failure at `verify_isolated_neuro_runtime_canary`, phase `registry_surface`; focused installer-contract 9/9, Aurion lane 11/11, install-contract 21/21 and `git diff --check` pass after the final source/test correction.
Learned: The Neuro runtime contract was already dynamic; the final activation blocker was stale deployment-canary literals, not a Neuro implementation defect.
Open: Draft PR and exact-head GitHub CI remain pending; after merge, rerun immutable publish/self-update and verify the live revision plus digest.
Next safe step: Create the Draft PR from the current-main branch and require terminal green exact-head CI.

### 2026-09-24 — Repository execution expectedHeadSha binding repair
Status: PARTIAL — source + regression verified; live deployment pending
Task: Bind missing repository `expectedHeadSha` server-side at the real repository execution boundary instead of requiring the frontend caller to supply it.
Decisions: Resolve the selected GitHub branch HEAD read-only via the existing `resolve_github_head` path, reject empty resolution, preserve the exact SHA through the existing job lifecycle, and update the canonical/shipping execution mirrors together. Add a regression proving a missing caller SHA is filled before job creation.
Touched surfaces: `backend/agent_runtime/repository_execution.py`, `scripts/sovereign-backend/agent_runtime/repository_execution.py`, `backend/tests/test_repository_execution.py`.
Evidence: Isolated workspace `job-83df4958ae2b` on `main@6baf7dd7d2ab179f580be65cf2f29c40bcf34484`; `test_repository_execution.py` 38/38, `test_repository_single_a2a_contract.py` 4/4, `test_agent_zero_only_execution_contract.py` 4/4; canonical/shipping modified files remain byte-identical after applying the same patch. Running `sovereign-backend` is healthy but still on the pre-patch immutable runtime, so no production-live claim is made.
Learned: The frontend can remain neutral about the revision while Sovereign itself binds the exact repository HEAD at the backend truth boundary; caller-supplied SHA remains accepted and unchanged when present.
Open: Draft PR exact-head CI and immutable runtime deployment/readback are still required.
Next safe step: Create the Draft PR, require terminal exact-head CI, then deploy and read back the exact revision/digest before claiming the frontend issue fixed live.

### 2026-09-25 — AgentWorkTimeline a11y cleanup carried forward
Status: PARTIAL — current-main patch prepared; CI/runtime readback pending
Task: Carry forward the reviewed AgentWorkTimeline accessibility/micro-UX improvements without overwriting newer Palette tests already integrated on main.
Decisions: Keep the semantic `<ul>/<li>` event structure, native detail/status/metadata tooltips, decorative `aria-hidden` indicators, focus-visible action affordances, and the existing current-main WorkerBlockerCard/MissionValidatorCard tests. Rework the stale PR test as an additive AgentWorkTimeline regression rather than deleting newer tests.
Touched surfaces: `src/features/product/components/AgentWorkTimeline.tsx`, `src/features/product/components/PaletteEnhancements.palette.test.tsx`.
Evidence: Source PR #2069 head `bcce3a17c717b954ea1ecfe50fb5184eac79e5e9` was green but GitHub reported `mergeable_state=dirty` against current `main@395d3b38507bb1e62af7aabe7c2418496f400c50`; its original test patch removed two newer test blocks. Fresh current-main workspace preserved those blocks, applied only the Timeline implementation delta, and added an additive Timeline accessibility regression.
Learned: A stale accessibility PR can be salvaged safely by transplanting only the functional delta and composing its regression with the current test suite instead of copying an obsolete aggregate test snapshot.
Open: Fresh current-main branch still needs exact-head CI and merge readback.
Next safe step: Run the targeted and required GitHub checks, then create and merge only the exact green head.

### 2026-09-25 — MergeBlastRadius optimization current-main refresh
Status: PARTIAL — functional delta prepared on fresh main; CI/readback pending
Task: Refresh the reviewed single-pass MergeBlastRadius gate optimization from stale PR #2097 onto the latest main without carrying stale branch metadata.
Decisions: Preserve the deterministic runtime optimization and focused score/decision regression; do not overwrite newer main content.
Touched surfaces: `src/features/product/runtime/mergeBlastRadiusGateRuntime.ts`, `src/features/product/runtime/architectureEnhancements.test.ts`.
Evidence: Source PR #2097 head `b08af178a12d6fab4db1bfb964be7e785e5afd53` became dirty after main advanced to the #2096 merge. Fresh workspace `job-f9257e03e4eb` materialized only the two functional/test paths from the exact source head; current-main Memory was read before editing.
Learned: A clean current-main refresh is safer than rebasing a stale performance branch when only two deterministic files carry the intended feature.
Open: Fresh current-main Draft PR publication and exact-head CI remain pending.
Next safe step: Publish the refreshed branch, close stale #2097, then merge only after terminal green checks.


### 2026-09-25 — Premium Sovereign control-surface design system
Status: VERIFIED repository/CI; runtime deployment unchanged
Task: Establish the production Frontend Design Premium layer for the canonical Sovereign Control Surface vNext.
Decisions: Keep the existing vNext control surface and runtime-readback truth boundary; centralize durable visual intent in DESIGN.md and reusable premium instrumentation tokens in the existing biomodular theme; use carbon surfaces, laser-red causal signalling, emerald evidence seals, and restrained motion rather than a generic dashboard restyle.
Touched surfaces: DESIGN.md; src/App.tsx; src/features/control-surface-vnext/theme/biomodular.css.
Evidence: PR #2106 at the pre-memory head passed 38 terminal CI checks with no failures; PatchMon fleet evidence reported the PR head revision-bound and mergeable/clean; no production deployment mutation was performed. Runtime resolver separately reported the existing deployed MCP revision/digest gap, which is unrelated to this frontend source change and is not claimed fixed here.
Learned: Premium visual quality should be encoded as a durable system and applied to the canonical shell without creating a parallel UI or weakening the runtime truth boundary.
Open: Re-run exact-head CI after this Memory entry changes the PR SHA; merge remains owner-authorized work only.
Next safe step: Verify the new exact PR head, then proceed with the normal review/merge gate if explicitly authorized.

### 2026-09-25 — Responsive truth-contract accessibility regression repair
Status: PARTIAL / repair prepared; exact-head CI reset pending
Task: Repair the failing responsive control-surface truth contract caused by the Modal accessibility hardening.
Decisions: Keep `aria-labelledby` with the stable React `useId()` title binding; update the regression contract to assert the actual accessible-dialog semantics instead of weakening Modal back to `aria-label`.
Touched surfaces: `src/features/control-surface-vnext/controlSurfaceTruthContract.test.ts`; `Memory.md`.
Evidence: PR #2106 exact head `4f946c4274b5fa15dc496b64d96856694f0caf27` Release Verification run `36161485222` failed 1/3820 frontend smoke tests because the unchanged truth-contract still expected `aria-label={title}`. The exact workflow log identified that stale assertion; the narrow replacement was applied in isolated workspace `job-ffa17689136c`, and the actual Modal source was re-read to verify it uses `aria-labelledby={titleId}`.
Learned: Accessibility semantic hardening must update its source-of-truth contract assertions in the same change block; otherwise the regression suite correctly reports the contract mismatch.
Open: The repaired head needs fresh exact-head CI; no merge or runtime-green claim is made yet.
Next safe step: Publish the test + Memory repair to PR #2106, require terminal exact-head CI, then merge only the verified final head.


### 2026-09-25 — Owner consent instrumentation without card UI
Status: PARTIAL / repository integration complete; exact-head CI pending
Task: Extend the canonical Sovereign Control Surface with a server-bound human-in-the-loop action/consent surface while preserving the existing runtime authority boundaries.
Decisions: Treat consent as instrumentation, not a dashboard card; show server-supplied request facts and verbatim rationale; expose only explicit approve/reject decisions for approval interactions; keep protected approvals fail-closed; use the shared modal's least-destructive initial focus, Escape handling, focus trap and restoration; do not add authority, credentials or local state as a substitute for backend truth.
Touched surfaces: src/features/control-surface-vnext/components/OwnerInteraction/OwnerInteractionModal.tsx; OwnerInteractionModal.test.tsx; Modal.tsx; adapter/production-adapter.ts; types/domain.ts; theme/biomodular.css; src/App.tsx; PR #2106 metadata.
Evidence: Workspace SHA-bound edits succeeded; focused regression coverage was added; PR #2106 now points at d291ee0177e5b5d6120e2dbf637e29a9e1739385; no production deployment mutation occurred. Local command execution was unavailable because the bounded workspace runner rejected the requested commands as not allowlisted; this is not treated as a test result.
Learned: Consent UX can reuse the existing approval endpoint and persisted-run model without creating a second authority layer; the UI can remain highly explicit without becoming a card grid.
Open: Exact-head GitHub CI is still running; no runtime-green claim is made.
Next safe step: Re-read the final PR head, verify terminal checks and review-thread state, then merge only through the owner-authorized exact-head gate.

### 2026-09-25 — AgentWorkTimeline premium system convergence
Status: PARTIAL — source/test delta prepared; CI and PR publication pending
Task: Optimize the existing AgentWorkTimeline so it participates in the shared Sovereign premium design system instead of maintaining a parallel local palette and inline layout rules.
Decisions: Preserve the runtime snapshot as the only state source; replace local color/geometry constants with shared biomodular tokens/classes; expose active state through `aria-busy`, status through a polite live region, blocker state through `role="alert"`, and expand/collapse through explicit `aria-expanded` + `aria-controls`; keep 44px interactive targets and responsive sizing.
Touched surfaces: `src/features/product/components/AgentWorkTimeline.tsx`; `src/features/control-surface-vnext/theme/biomodular.css`; `src/features/product/components/PaletteEnhancements.palette.test.tsx`; `Memory.md`.
Evidence: Isolated workspace `job-0824f8203ff8` is based exactly on main `fdacfc31ec21994098a543c041cd18561e1abff2`. Source diff now removes the Timeline-local palette and inline geometry, adds shared premium timeline classes, and extends the existing Timeline regression with class/ARIA assertions. The bounded local check runner rejected generic check commands as not allowlisted; this is not treated as a test result. A YAML/JSON schema scanner was intentionally not used as code validation because it cannot parse TSX/CSS and reported format mismatch on all three frontend files.
Learned: The Echoes of Aurion inventory's core State → Evidence → Readback → Projection → Interaction → Command → State boundary is best reflected by making runtime status semantics explicit in the presentation layer rather than introducing client-side state claims.
Open: Exact-head frontend CI, Draft-PR publication, review/merge, and production runtime/readback remain pending.
Next safe step: Publish the exact current workspace head only after the owner-authorized Draft-PR gate, then require terminal CI and the normal runtime/readback checks before any live claim.

### 2026-09-26 — SovereignControlFrame premium convergence
Status: PARTIAL — source/test delta prepared; exact-head CI and publication pending
Task: Continue the Frontend Design Premium integration from AgentWorkTimeline into the canonical SovereignControlFrame without creating a parallel UI or changing runtime truth ownership.
Decisions: Remove screen-local signal colors, move frame geometry/semantics into shared biomodular tokens/classes, remove wall-clock display from the status surface, replace the 393px cap with responsive 320px+ behavior, use 44px runtime/module controls, add explicit `aria-busy`, `aria-expanded`, `aria-controls`, `aria-pressed`, keyboard-scrollable evidence regions, and keep runtime state projection-only.
Touched surfaces: `src/features/product/components/SovereignControlFrame.tsx`; `src/features/product/components/SovereignControlFrame.test.tsx`; `src/features/control-surface-vnext/theme/biomodular.css`; `Memory.md`.
Evidence: Current source baseline is `main@9b4c0a6ba45b9b726434742e6621b181264d6051`; working integration remains on the exact prior workspace head `fdacfc31ec21994098a543c041cd18561e1abff2`. Wolfram contrast calculation confirms project semantic text/state pairs against Carbon meet the intended contrast range except `Text Dim` as a non-primary metadata color (2.62:1); existing DESIGN.md already assigns Text Dim to low-priority metadata. PatchMon runtime evidence reports its core stack healthy, but unrelated active alerts/reboot/update conditions remain, so no deployment-green claim is made.
Learned: The control frame should read as an instrument surface whose semantic state comes from the existing runtime state model; time-of-view and local color constants add no truth and create avoidable drift.
Open: Current exact-head component/test suite has not yet been executed by an allowlisted Node runner; Draft PR, terminal CI, browser/runtime verification and merge are pending.
Next safe step: Publish the exact workspace head, consume terminal CI as the authoritative test result, then perform exact-head/revision/readback checks before any merge or live correctness claim.

### 2026-09-26 — Timeline regression assertion repair
Status: PARTIAL — test repair prepared; exact-head CI pending
Task: Repair the AgentWorkTimeline accessibility regression that failed the Release Gate after the premium convergence.
Decisions: Keep the component behavior unchanged; after expansion, assert the newly rendered collapse control instead of reading `aria-expanded` from the expand control that React correctly removes from the DOM.
Touched surfaces: `src/features/product/components/PaletteEnhancements.palette.test.tsx`; `Memory.md`.
Evidence: Exact-head Release Verification run `36256183818` bound to `f2792e1e888b00e686c24ecd745efaca9546cd94` failed only `Runtime Unit Tests`; frontend smoke reported 3818 passed, 1 failed, 2 skipped, identifying this Timeline test. Runtime source confirms `draft_pr_ready` is terminal and `isActiveState` excludes it. The failing assertion was a stale-reference check on the removed expand button; the narrow test-only repair was applied without changing runtime behavior.
Learned: Expand/collapse tests must assert the control currently present in the DOM after the state transition, not the DOM node that the transition intentionally removes.
Open: The rerun is currently executing against the same exact head; merge remains blocked until terminal green evidence.
Next safe step: Consume the rerun result, then perform exact-head revision/review/readback checks before merge.
### 2026-09-26 — Neuro canary failure evidence hardening
Status: PARTIAL — diagnostic instrumentation prepared; runtime repair not yet verified
Task: Preserve the existing fail-closed Neuro deployment canary while making a contract-status AssertionError diagnostically actionable without returning credentials or mutating runtime state during diagnosis.
Decisions: Keep the existing isolated read-only canary and its execution/approval boundaries unchanged; on failure, emit bounded, secret-free contract fields when the assertion carries the structured Neuro status object, and otherwise only a bounded error message.
Touched surfaces: `tools/sovereign-chatgpt-mcp/deploy/install-on-vps.sh`; `tools/sovereign-chatgpt-mcp/tests/test_install_contract.py`; `Memory.md`.
Evidence: Main remains `9215436b10c13115f50b2582da7e5422004ce043`. The failed self-update is bound to `verify_isolated_neuro_runtime_canary` / `contract_status` / `AssertionError`; direct runtime readback currently shows the existing container healthy, `MCP_PROTOCOL_READY`, and broker `BROKER_READY`, while aggregate self-update status remains FAILED. Source inspection confirms GitHub access uses the ephemeral GitHub App installation flow and removes persistent `GITHUB_TOKEN`; the secure tunnel transports only the loopback MCP endpoint.
Learned: The prior canary failure envelope discarded the assertion payload entirely, so an exact structured contract defect could not be distinguished from other AssertionError paths. The repository already has read-only contract fields suitable for bounded diagnosis.
Open: The V2 workspace/auth bridge still reports missing `GITHUB_TOKEN` and is not currently consuming the deployed tunnel/App-auth boundary; no persistent token has been introduced.
Next safe step: Run the targeted installer-contract and Neuro tests on this branch, publish a Draft PR, consume terminal CI, then retry the exact revision-bound self-update and inspect the now-bounded canary evidence.
### 2026-09-26 — Neuro canary diagnostic propagation
Status: PARTIAL — diagnostic propagation prepared; production runtime verification pending
Task: Preserve bounded Neuro contract details from the isolated installer canary through the self-update failure reason and coordinated-release reconciler.
Decisions: Keep the existing fail-closed canary and GitHub/tunnel auth boundaries unchanged; extend only the secret-free `phase=…;error=…` envelope with an optional compact `details=` field, while keeping historical detail strings valid.
Touched surfaces: `tools/sovereign-chatgpt-mcp/deploy/install-on-vps.sh`; `tools/sovereign-chatgpt-mcp/deploy/reconcile-main-release.py`; `tools/sovereign-chatgpt-mcp/tests/test_coordinated_release_reconciler.py`; `Memory.md`.
Evidence: The previous exact-head MCP run on the branch reached 1078 passed, 12 skipped, 1 warning; its only failure was the expected fixture mismatch after the first evidence-envelope extension. Source inspection shows Self-Update passes the installer failure reason through its bounded status detail, while the reconciler previously rejected any appended diagnostic fields.
Learned: The correct propagation boundary is the installer failure reason itself; no second GitHub credential path or tunnel-specific token handling is needed.
Open: New exact-head CI after this propagation patch and subsequent production self-update remain pending.
Next safe step: Consume terminal CI, then merge only after exact-head green evidence and retry the self-update to obtain the concrete `contract_status` mismatch.
### 2026-09-26 — Neuro diagnostic parser regression repair
Status: PARTIAL — test correction prepared; terminal CI and production verification pending
Task: Correct the regression-test helper introduced for bounded Neuro canary diagnostic propagation.
Decisions: Load the reconciler module through its existing `_load()` helper before asserting the parser contract; no production behavior changed.
Touched surfaces: `tools/sovereign-chatgpt-mcp/tests/test_coordinated_release_reconciler.py`; `Memory.md`.
Evidence: Exact-head CI `36261661268` on `88ed11503383fa0a7505faf266afee31226a7932` reached 1079 passed, 12 skipped, 1 warning with one isolated `NameError` because the new test referenced an unloaded `module`. Source inspection confirmed the production parser patch itself was the exercised target and the test failure occurred before parser execution.
Learned: New parser regression tests must use the repository's established dynamic module loader when testing executable deployment scripts.
Open: Fresh exact-head CI, merge, and exact-revision runtime self-update remain pending.
Next safe step: Consume the new CI run for this test-only correction, then continue with the existing exact-head and runtime evidence gates.
### 2026-09-26 — UX scanner route truth alignment
Status: PARTIAL — scanner contract corrected; terminal CI and runtime verification pending
Task: Align the production UX contract scanner with the current generic adapter readback route.
Decision: Keep the implementation on the current persisted single-agent readback path `/api/user/agent/single/runs/:id`; update only the scanner's stale Swarm-route expectation and message.
Touched surfaces: `scripts/sovereign-ux-contract-scan.mjs`; `Memory.md`.
Evidence: Release Verification `36261836922` on exact branch head `f5ddb80dd3680ff8ae3ead569b89b48ca314fc7c` ran 3820/3823 frontend smoke tests successfully and failed the UX scanner only at `adapter:generic-run-readback`. Direct source inspection of `production-adapter.ts` shows `getRun()` reads `/api/user/agent/single/runs/${encodeURIComponent(requested)}`.
Learned: The correct repair is to remove stale contract expectations rather than reintroduce deprecated Swarm routing into the live adapter.
Open: New exact-head CI on this scanner correction, then merge and retry the immutable runtime self-update.
Next safe step: Consume terminal exact-head gates and keep the Neuro/Auth changes unchanged.
### 2026-09-26 — Publication readback eligibility regression repair
Status: PARTIAL — adapter repair prepared; terminal CI and runtime verification pending
Task: Prevent vNext repository-session readback from probing the Draft-PR publication endpoint before a persisted job reaches an eligible Draft-PR state.
Decision: Gate publication readback on backend-owned `prState` values `ready` or `created`; keep the existing independent GitHub readback path intact for actual Draft-PR-capable jobs.
Touched surfaces: `src/features/control-surface-vnext/adapter/production-adapter.ts`; `Memory.md`.
Evidence: Release Verification `36262099192` on `616f2a2e466af8be09b71b23250c257cc0666da2` failed only two Playwright endpoint-contract scenarios because the blocked persisted repository job triggered unexpected `GET /api/user/agent/jobs/<jobId>/publication-readback`; the backend lifecycle source defines `pr_state='ready'` in `mark_draft_pr_prepared` and `pr_state='created'` in `mark_draft_pr_created`.
Learned: Publication readback is a post-gate projection, not part of blocked/validating session rehydration. Conditioning it on the persisted backend state removes the redundant request without weakening verified Draft-PR readback.
Open: Fresh exact-head CI and merge/runtime verification remain pending.
Next safe step: Consume terminal CI; if green, merge only at exact head and retry the immutable self-update so the bounded Neuro canary evidence can expose the remaining contract defect.
### 2026-09-26 — Neuro contract assertion evidence
Status: PARTIAL — canary assertion context hardened; production re-run pending
Task: Preserve the concrete contract-status assertion context when the isolated Neuro canary fails with a plain AssertionError.
Decision: Add a secret-free `contract_status.<field>:...` assertion message for the four contract checks and preserve bounded AssertionError text in the existing diagnostic envelope.
Touched surfaces: `tools/sovereign-chatgpt-mcp/deploy/install-on-vps.sh`; `tools/sovereign-chatgpt-mcp/tests/test_install_contract.py`; `Memory.md`.
Evidence: Exact main revision `ab32b5afac2c0d3a89aafcaba5dbfbf2b4ed406e` failed the revised self-update at `verify_isolated_neuro_runtime_canary / contract_status / AssertionError`. The preceding exact-head CI for PR #2114 was terminal green, and the direct live container remains healthy, so the missing information is the failing contract field, not container liveness.
Learned: A bare AssertionError has no payload, so diagnostic hooks must attach bounded, non-sensitive contract summaries at the assertion site to make the failure actionable.
Open: New CI/Draft PR plus exact-revision runtime retry are pending.
Next safe step: Run terminal CI for this focused canary-evidence patch, merge if exact-head green, then retry the same immutable image path and consume the newly propagated assertion context.

### 2026-09-26 — Live-path scanner truth alignment
Status: PARTIAL — scanner contract repaired; PR/CI and runtime verification pending
Task: Align the vNext live-path scanner with the repository-bound production adapter actually injected by the canonical control-surface context.
Decisions: Keep `repository-bound-adapter.ts` as the vNext execution owner; change only the scanner's stale expectation from the legacy base adapter Swarm route to the repository-bound `/api/user/agent/repository/run` route and authenticated session contract.
Touched surfaces: `scripts/sovereign-live-path-scan.mjs`; `Memory.md`.
Evidence: Exact `main@21866343af61e13e83c9b7b366aa3549dc4487a1` failed `Sovereign Runtime Contract Scan` only at `vnext:production-adapter`. Source readback shows `context.tsx` imports `./repository-bound-adapter`, whose `runSingleAgent()` posts to `/api/user/agent/repository/run`; the base adapter intentionally retains non-repository single-agent readback at `/api/user/agent/single/runs/:id`.
Learned: Contract scanners must validate the actual injected production implementation, not a superseded base-class route that is no longer the vNext repository execution owner.
Open: The scanner fix now needs exact-head GitHub CI; deployment remains blocked by the independent Neuro canary/registry evidence problem.
Next safe step: Create/update the Draft PR from this exact workspace, consume terminal CI, then retry the current immutable MCP self-update only after the CI evidence is green.
### 2026-09-26 — Neuro canary hook NameError repair
Status: PARTIAL — hook repair prepared; terminal CI and runtime retry pending
Task: Prevent the isolated Neuro deployment canary failure hook from masking a real AssertionError with its own NameError.
Decision: Import Python `re` in the embedded canary because `_safe_canary_exception_details()` uses `re.sub`; no canary assertions or runtime semantics changed.
Touched surfaces: `tools/sovereign-chatgpt-mcp/deploy/install-on-vps.sh`; `Memory.md`.
Evidence: Exact main `65832c46071ff06dc2af4c8821a0f9c289779def` had MCP image CI green and self-update restarted the container, but the post-install canary ended as `phase=unclassified;error=UnknownError`. Source inspection showed the hook calls `re.sub` without importing `re`; the live rollback container retained the old registry after failure.
Learned: A diagnostic hook is part of the failure contract and must itself be dependency-complete; otherwise the original contract AssertionError becomes invisible and the self-update parser correctly falls back to UnknownError.
Open: This exact branch needs terminal MCP/Release CI, then the immutable MCP self-update must be retried and its live registry/revision/digest read back.
Next safe step: Consume exact-head CI, merge only when terminal green, then retry the same immutable self-update and verify the Neuro tool surface through the real MCP endpoint.

### 2026-09-26 — Neuro tool-lane registration ordering hardening
Status: PARTIAL — launcher ordering repair prepared; CI and runtime retry pending
Task: Keep the five Neuro/Teacher registrations after all other module registrations so the canonical lane is present when the deployment canary counts the live tool surface.
Decision: Move the existing single Neuro registration call to the end of module registration and before output-contract/enforcement installation; keep the expected Private Owner Mode count at 288.
Touched surfaces: tools/sovereign-chatgpt-mcp/launcher.py; tools/sovereign-chatgpt-mcp/tests/test_neuro_deployment_install_contract.py; Memory.md.
Evidence: main 658f2837cca76c17ac0a37b32e9a0d69979a80f4 reached the isolated deployment canary and reported a runtime registry count of 283 against the expected 288. The predecessor comparison showed no removal of five legacy tool implementations.
Learned: The observed five-tool delta is consistent with the Neuro/Teacher lane being absent after composition; lowering the 288 gate would hide the defect.
Open: Exact-head CI and the production self-update retry remain pending.
Next safe step: Consume terminal exact-head CI, retry the exact current-main self-update, then verify the live Neuro names and total registry count.

### 2026-09-29 — Unified-App Error Hunter: CI gateway fixture drift
Status: PARTIAL — root cause fixed in branch; terminal CI and runtime verification pending
Task: Repair the unified frontend/backend same-origin contract after the release unit gate failed on the exact unified-app revision.
Decisions: Keep the web product's API defaults same-origin; scope the production `VITE_ADMIN_API_BASE` gateway override to native/package build paths and explicitly clear it for browser unit tests. Keep the GitHub App OAuth callback absolute because it is an external provider redirect binding, not a browser API base.
Touched surfaces: `.github/workflows/android.yml`; `src/features/product/llm/adapters/primaryBridgeAdapter.test.ts`; `scripts/audit-test-coverage-map.mjs`; `tests/e2e/frontend-endpoint-contract-smoke.spec.ts`; `scripts/frontend_test_gate.py`; `Memory.md`.
Evidence: Android validation run `36491277485`, job `109160197936`, checked out exact `0b2f24db548386e23d45cead1dc1636eecdee2df` and failed the `endpoint-client-vitest` stage with 9 failures / 16 passes / 0 skips. The same job exposed `VITE_ADMIN_API_BASE=https://sovereign-backend.arelorian.de` as a job-level environment value. All nine failures were endpoint-client assertions whose expected contract is now relative/same-origin. Branch `sovereign/chatgpt/1790634034-unified-app-error-hunter` is 5 commits ahead of main with no divergence and contains the scoped CI/test-contract fixes; no OAuth callback was rewritten.
Learned: A native build-time gateway variable must not leak into browser unit-test evaluation of same-origin defaults; otherwise the test suite measures CI configuration instead of the unified web product contract. Provider redirect URIs remain a separate absolute boundary.
Open: Terminal CI for the new head and independent runtime/readback evidence are still required before merge or any Green-State claim.
Next safe step: Open the Draft PR, consume the targeted/broad GitHub checks on the new exact head, then review the adjacent endpoint/route and authority-boundary families for additional confirmed drift.

### 2026-09-29 — Unified-App Error Hunter run 2: E2E gateway contamination
Status: PARTIAL — source-level root cause confirmed and patched; terminal CI remains pending
Task: Remove the remaining split-origin assumption from the default browser E2E build after the unified-app migration.
Decision: The normal browser E2E job must build with an empty `VITE_ADMIN_API_BASE`, preserving same-origin application routing. The explicit live-five-path job keeps its own loopback API base and production backend proxy target; native Android release retains the real external gateway where required.
Touched surfaces: `.github/workflows/e2e-testing.yml`; `src/features/control-surface-vnext/liveSessionContract.test.ts`; `tests/e2e/frontend-endpoint-contract-smoke.spec.ts`.
Evidence: Current main `6a28679690bb76478a1da4c8098b0e84b77e460d` still had top-level `VITE_ADMIN_API_BASE=https://sovereign-backend.arelorian.de` in `e2e-testing.yml`. The default browser job builds with Vite and has no backend proxy target configured; application code reads `import.meta.env.VITE_ADMIN_API_BASE`. The E2E suite globally intercepts `**/api/**` and previously recorded only the request path, so a browser test could pass while requests were compiled to the external gateway instead of same-origin. The smoke now records and asserts request origin against the loaded app origin. Current CI `Current App E2E Smoke` was green on main, which therefore does not prove same-origin request construction.
Learned: Same-origin E2E requires both runtime request interception and build-time endpoint configuration to be aligned; a broad Playwright route mock can otherwise mask an origin regression. Vite documents that `VITE_*` values are exposed to client code and statically replaced during build.
Open: New head requires terminal E2E, type/test/build and independent runtime readback before merge; no product runtime mutation is claimed by this test-only/config-only fix.
Next safe step: Consume the exact-head GitHub checks, then continue the adjacent routing/consent/observability hunt only from the new head.
### 2026-10-01 — MCP Private-Owner canary count alignment
Status: PARTIAL — installer/test repair verified; MCP redeployment pending
Task: Correct the private-owner deployment canary expectation that blocked the exact main@e92120eea8ff4f254ce0a19a1358d2b8255734d9 MCP rollout.
Decisions: Align the Private Owner Mode EXPECTED_MCP_TOOL_COUNT with the current canonical live registry contract at 258; do not lower the canary based on the failed runtime alone.
Touched surfaces: tools/sovereign-chatgpt-mcp/deploy/install-on-vps.sh; tools/sovereign-chatgpt-mcp/tests/test_neuro_deployment_install_contract.py; Memory.md.
Evidence: Immutable MCP image for e92120ee... is published as sha256:83266846fcf93403aa6ea056274ea63365f5caf59158bbbb9c93751b6e70757c. Current VPS readback still shows the rollback image sha256:6040a4dabdc192867295644b24a33913fc9f33ad44399c04afc650b67da94a50, bound to revision 50925f32489fe8dff4192e9320787a8009f89ce0. The live Neuro contract reports registry tool count 258. Exact local embedded-canary contract test passed 9/9 after changing the private-owner expectation from 288 to 258; installer contract passed 21/21; runtime-boundary contract passed 2/2; git diff --check passed. Coordinated-release reconciler test suite remained 25 passed / 13 failed because the isolated runner has no systemctl, unrelated to this count repair.
Learned: The release blocker was a stale private-owner count expectation. The current source and live rollback registry both use 258, while the installer still promoted 288 during Private Owner Mode, causing the new MCP image deployment to fail closed and roll back.
Open: The corrected installer is not yet merged or deployed, and the independent runtime receipt remains red.
Next safe step: Publish the repair as a Draft PR, consume terminal GitHub checks, then rerun the exact immutable MCP deployment and independent runtime receipt against the repaired head.

### 2026-10-01 — Sovereign MCP auth-proxy network recovery
Status: PARTIAL — persistent topology repair and focused regressions verified; full CI/runtime pending.
Change: Preserve loopback-only MCP publishing and Supabase while joining the existing sovereign-mcp-auth-internal network. Align the structured Compose regression with both required networks. Remove one duplicate crypto import that blocked the repository-wide CI parser, with a Node --check regression that never executes the production smoke.
Learning: Plugin registration, Docker upstream reachability and immutable MCP rollout are separate boundaries. The coordinated release workflow already runs on main pushes and successfully reached the VPS; its legacy manual bootstrap is a different path.
Evidence: PR #2162 head 663144b407ba13274bd433bc4781993150b378de completed with 1,080 MCP tests passed, one stale network assertion failed and 12 skipped. All three focused regressions passed after repair. Private workspace plugin Plugin_6d4d1ed827f48191a999eaeccc0067f7 was independently confirmed in workspace 7970213e-99dc-4611-a6fe-07adb3cc58b9. Run 36795623217 returned MCP_UPDATE_FAILED_BACKEND_PRESERVED at verify_live_tool_surface_and_widget_domain; the rolled-back MCP still had only supabase_default.
Open: New exact-head terminal CI, merged-revision image/runtime receipt, authenticated public initialize/tools-list and a successful ChatGPT tool invocation are required before claiming recovery.


### 2026-10-01 — Scoped MCP registry and public OAuth routing recovery
Status: IMPLEMENTED_IN_REPOSITORY — focused checks passed; exact-head CI and runtime deployment pending.
Change: Add the declared Aurion Admin MCP scope lane to the installer's base tool expectation and require its names; keep live registry and widget-domain assertions. Repair only the existing proxy's seven confirmed MCP/OAuth paths above Aurion's router priority through the canonical installer, preserving FusionAuth, root/Admin MCP discovery, auth settings and network attachments. Pin the proxy's current local immutable image identity and retain a private exact-byte Compose backup and bounded rollback.
Learning: The predecessor registry at 258 is not the new private-owner image's registry: the enabled read-scope Admin lane adds 30 tools. Internal proxy metadata was correct, but Aurion's Host-only priority 1000 intercepted the public MCP discovery and OAuth bridge paths.
Evidence: PR #2162 exact head 14b4a100aadcc28fd9baa67a349f1e06682e144e completed all applicable checks green and merged as bfc39305cb30fe1bedfce7dc7c400b54577905a7. Release run 36855378896 failed at verify_live_tool_surface_and_widget_domain and rolled back. Its candidate image and a separate isolated inspection with no production env files, volumes or network both verified 288 tools and the required widget domain; the rollback image had 258. Pinned-SSH readbacks confirmed the proxy's FusionAuth configuration and path-specific metadata. Nine routing regressions, including permission denial and exact-byte rollback, and shell/Python syntax checks passed locally; declared scope calculator returned 288/293/306/311 and rejected invalid scope with the bundled requests dependency.
Open: Exact-head aggregate CI, the merged-revision immutable release and signed runtime receipt, authenticated public MCP tools, and an actual ChatGPT tool call remain required before claiming recovery.


### 2026-10-01 — Scoped registry Neuro deployment canary recovery
Status: TESTED_AT_REVISION — isolated candidate-image canary passed; exact-head CI and production receipt pending.
Change: Make the existing canary request the private MCP state explicitly while retaining its exact mcp_self_update_status selection and every no-execution, replay, tamper, provenance and cleanup assertion. Report the independently validated configured tool count and guarded names. Exercise the real embedded canary across baseline and all four declared Admin/Wolfram scope configurations.
Learning: The generic runtime-status fixture selected the valid newly registered aurion_runtime_identity tool. The resulting route_preview assertion, rather than registry drift, caused the release rollback; its failure hash matched an isolated reproduction exactly.
Evidence: Main e38064a11d43629c75d4540e9c11e155cda9f50f release 36863912603 rolled back at verify_isolated_neuro_runtime_canary. Diagnostic 36893900319 reproduced failure SHA-256 492e90f8e52237890a26331640d6c369b9629fd17789e47bdc684ca807a7a44a in the same immutable image without production env files, volumes or network. Diagnostic 36895026989 passed the complete unchanged guard assertions with the precise mission and 288 registered tools; its old hard-coded report counts are corrected by this patch.
Open: Exact-head CI, merged-revision immutable deployment and signed runtime receipt, public FusionAuth/MCP discovery and an authenticated ChatGPT tool call remain required before claiming recovery.

### 2026-10-02 — QuickNode Bitcoin RPC preparation
Status: PARTIAL — tested locally; account authentication and production runtime blocked.
Change: Add explicit protected-HTTPS QuickNode mode alongside default Core Basic Auth; mirror the adapter, restrict ingestion reads, reject redirects, redact credential-bearing errors, verify mainnet/genesis/full blocks before writes, bind workflow inputs through environment variables, require persistent storage outside checkout, and run new regressions in the existing Bitcoin CI job.
Learning: The QuickNode management API key, private RPC endpoint URL, GitHub secrets and persistent indexer are separate boundaries. A connector connection or passing adapter fixture cannot prove hosted RPC or full-chain readiness.
Evidence: Source main@819413c3b165662e5f9225f0268784655b320dfa lacks QuickNode auth mode; 61 focused local tests pass, including actual local HTTP-to-SQLite ingest/resume over an explicit fixture, workflow execution gates and mirror parity. Both QuickNode list-chains/list-endpoints calls returned HTTP 403 AuthenticationError for the configured x-api-key. No endpoint, secret, production store or service was changed; no external Bitcoin RPC success is claimed.
Open/next: Read exact-head CI, repair QuickNode account authentication through a secure connection channel, verify endpoint permissions/quota and historical blocks, provision/read back issue #2089's persistent runner/store, then execute a bounded real ingest before an authorized full-chain run. Merge and release remain separately evidence-gated.


### 2026-10-02 — Unified PR backlog review
Status: TESTED_AT_REVISION — local checks passed; exact-head CI and merge readback pending.
Change: Review all 16 open PRs from main bc51ae5f1d24de3b185cef2456a4f4b9643b05ba; combine useful source changes from twelve, reject empty #2166 and unsafe/disconnected #2161, #2156, #2148. Preserve canonical frontend/backend ownership, repair stale PyJWT installer expectation and three existing TypeScript/runtime projection contracts.
Learning: An accepted abort is not a cancelled backend job; wait for independent phase readback. Do not optimize duplicate matching or cache mutable public inputs without preserving behavior.
Evidence: 169 focused frontend tests, 25 runtime/adapter tests, 16 MCP/auth tests; final release gate 25 endpoint tests, 3,830 smoke passes (two skipped), 90 integration passes; production build and artifact smoke passed. Static architecture scans are advisory. Local Chromium download failed; browser E2E remains delegated to CI. Details: docs/reviews/PR_BACKLOG_REVIEW_2026-10-02.md.
Open: Exact-head terminal CI, merge/main readback and closing superseded originals; no production runtime claim.


### 2026-10-02 — Admin response-body loading deadline
Status: TESTED_AT_REVISION — local verification complete; exact-head CI and authenticated production readback pending.
Task/decision: Repair the shared Admin API client's unbounded response-body read. Keep the existing request deadline active through success/error JSON consumption, propagate body aborts as bounded timeouts, and retain immediate 401/403 authority revocation and backend blocker details.
Touched surfaces: src/features/admin/api/adminApiClient.ts; src/features/admin/api/adminApiClient.loading.test.tsx; Memory.md.
Evidence: Baseline main@15cd8adb941cb981cc87894f974577c0e68bab3e; actual loopback HTTP streams reproduced four failures before the fix, including loading=true in the real users hook. After repair: 18 Admin tests, 25 endpoint tests, 3,837 smoke passes (two skipped), 90 integration tests, three canonical Admin delivery tests, type-check, production build, artifact smoke, static live-path/UX scans and diff check passed. Client Git blob 0e127d4cd6093eacf42e71a714bc8fb13debdd91. Public runtime /health returned that baseline revision with digest sha256:e031a66b5d4cc180f2302981ac059ff230c0e472e98cf8829ec99529e85055bd; /admin/ returned CANONICAL_REACT_ADMIN; unauthenticated /api/admin/ping returned 401.
Learned: fetch resolves when headers arrive; clearing the timer there leaves res.json() and every dependent loading projection unbounded. This reproducible client defect is not yet proof of the owner's authenticated production outage cause.
Open/next: Publish the Draft PR, consume terminal exact-head CI, obtain the required specific owner merge approval, then use the existing immutable coordinated release and verify authenticated data/runtime identity. No production mutation or authenticated recovery is claimed.


### 2026-10-02 — Repository executor and Runtime Monitor evidence
Decision: Restore the missing live permission gate, persist unexpected submit failures, and project owner/job-bound SDK evidence into the Runtime Monitor. Preserve server timestamps; distinguish claim-bound executor heartbeats from progress and polling.
Evidence: Nine submit, six UI and three real HTTP body regressions reproduced the defects. Initial exact-head CI passed 1,322 backend tests including five PostgreSQL checks; production read-only validation confirmed the evidence query and owner isolation. The reported job has no SDK/heartbeat/file evidence and now has a persisted cancellation. GET deadlines cover response bodies; heartbeat age continues during failed polling.
Next: Consume final exact-head CI, obtain specific merge/release authorization, then independently verify deployed execution. No production recovery is claimed.

### 2026-10-03 — Live chat registries, credit readback and explicit Paid repository mode
Decision: Replace empty Agents/Attachments projections with authenticated persisted agent tasks and existing integration readbacks. Display ledger-verified account/provider credits. Bind explicit Paid selection to the existing permission chain and OpenRouter reservation/actual-cost owner; Free never bills or escalates to Paid.
Evidence: Six registry/balance regressions and ten UI regressions failed before implementation. Local validation passes 149 UI tests and 135 focused backend tests; two workspace ownership checks remain required in CI because local mapped-filesystem chown is unavailable. Seven shipping-schema PostgreSQL checks require the disposable CI service. Paid stages reserve before provider I/O and settle before completion; the request ceiling matches the SDK turn ceiling.
Next: Verify the expanded exact head in CI and the deployed authenticated UI/runtime. The original cancelled job is not replayed. No new production Paid call or recovered repository execution is claimed.


### 2026-10-03 — PR #2180 communication-provider secret masking refresh
Status: VERIFIED review; merge gated by refreshed exact-head CI
Task: Rebase PR #2180 onto current main and re-check communication-provider secret masking for false positives and obvious label gaps.
Decisions:
- Preserve the narrow provider-label additions; do not add speculative bare-token patterns.
- Add regression coverage for common provider env labels and for plain provider-name text without assignment syntax.
Touched surfaces: `src/shared/utils/crypto.ts`, `src/shared/utils/crypto.test.ts`, `Memory.md`.
Evidence:
- Original PR head `c3249578559095a61f907ac38fee30528d4529dd` had five exact-head workflows green: Sovereign ChatGPT MCP, Release Verification, Integration Plan Lane Gate, Sovereign Continuity Evidence, Sovereign Agent Backend.
- Main was confirmed at `b2b9d131f00bfe5a551cf5b65dfbacdff8fcf93a`; its intervening changes did not touch either crypto file.
Learned: Existing generic suffix labels already cover standard provider env names such as `*_API_KEY`, `*_AUTH_TOKEN` and `*_API_SECRET`; the provider-specific additions safely cover shorter aliases without masking ordinary prose.
Open: Refreshed exact-head workflows must be green on the resulting PR revision before merge.
Next safe step: Verify all five exact-head workflows on the refreshed head, then mark ready and merge only if mergeable.


### 2026-10-04 — Revision-pinned Bolt.diy snapshot executor
Status: VERIFIED repository integration; external Bolt runtime transport not claimed
Task: Add Bolt.diy as a Sovereign external development executor for ZIP-based repository snapshots with optional Python/Blender/game-dev add-ons.
Decisions: Model Bolt as `bolt-diy-snapshot` on `remote-snapshot`; pin every job/result to an exact Git SHA; probe add-ons instead of assuming them; keep production/VPS/DB/gameplay/direct-merge authority false.
Touched surfaces: `src/features/product/runtime/sovereignBoltSnapshotExecutor.ts`; its test; `agentWorkspaceRuntime.ts` + test; `docs/BOLT_DIY_SNAPSHOT_EXECUTOR.md`.
Evidence: PR #2186 pre-memory head `088b764b47fff52e6febdb479618665e365b76b1`; Sovereign Agent Backend, Boundary Ledger Drift, Sovereign ChatGPT MCP, Sovereign Continuity Evidence, Integration Plan Lane Gate and Release Verification all completed success on that exact revision.
Learned: Bolt's ZIP import is a remote snapshot, not a durable local workspace; add-on availability must be observed and revision provenance must survive the ZIP boundary.
Open: No live Bolt transport/API handshake or external add-on probe is claimed in this repository-only integration.
Next safe step: Wire the real HTTPS/transport adapter only when Bolt exposes a stable authenticated API/contract, preserving this exact-revision/evidence boundary.


### 2026-10-04 — Open-PR backlog consolidation
Status: VERIFIED repository integration; no production runtime claim
Task: Review every open Sovereign PR, preserve only evidence-backed changes on current main, and close duplicate/unsafe branches.
Decisions: Salvage #2185, #2184, #2182 and #2179 into consolidated Draft PR #2187; reject #2183, #2181, #2178 and #2175 for failing routing regressions, unbenchmarked cache complexity, a non-canonical fallback-metadata path, or unreliable disabled-button tooltips. Keep merge authority separate.
Touched surfaces: bounded GitHub PR evidence parsing; provider secret masking; Scan Finding and Repo Readiness accessibility; docs/reviews/OPEN_PR_BACKLOG_REVIEW_2026-10-04.md; original PR conversations/states.
Evidence: pre-memory head 78f321914467b500bf0ac3fdadbd7bbc4410b495 passed Release Verification 37182605244, Sovereign Agent Backend 37182605241, Sovereign ChatGPT MCP 37182605233, Integration Plan Lane Gate 37182605283, Boundary Ledger Drift 37182605224 and Sovereign Continuity Evidence 37182605243. Original red heads #2184/#2179 failed hidden-details accessibility assertions; #2183 failed two PAL routing regressions. All eight original PRs were reviewed and closed with rationale.
Learned: Old green checks do not make stale branches safe; re-deriving useful deltas on current main exposed interaction-test defects and prevented disconnected metadata/speculative performance changes from entering the canonical path.
Open: This Memory append changes the PR head, so final exact-head CI remains required. Draft PR #2187 stays unmerged until a merge is explicitly authorized.
Next safe step: Verify the final #2187 head across the six required workflows; only then mark the consolidation ready for an explicitly authorized merge.

### 2026-10-05 — Repository FreeLLM 400 failover and credit truth
Status: SOURCE_REGRESSION_VERIFIED — six exact-head PR workflows passed on pre-Memory head; live rollout/readback still pending
Task: Repair repository-local jobs that terminally blocked on the first `FREELLM_REQUEST_REJECTED` despite remaining verified FreeLLM candidates, and stop the control surface from conflating account credits with Paid provider-funded balance.
Decisions: FreeLLM HTTP 400 advances only to the next verified Free quota scope and only before any repository mutation; after effects, replay remains fail-closed; no Free-to-Paid fallback. Preserve the provider-funded Paid safety boundary while exposing `provider_funded_credits_required` separately from the verified account balance.
Touched surfaces: cognitive failure classification; repository executor/revolver cooldown; canonical/shipping control readback; vNext ChatSurface/client; focused backend/UI regressions, including 46 verified FreeLLMAPI canaries with 1545 account credits and zero provider-funded Paid budget.
Evidence: Pre-Memory head `39d7c3c73c015af4af9e45827ae2822ef73d1d44` passed Release Verification 37369677297, Boundary Ledger Drift 37369677274, Sovereign ChatGPT MCP 37369677234, Sovereign Agent Backend 37369677329, Sovereign Continuity Evidence 37369677361 and Integration Plan Lane Gate 37369677369; the 46-canary resolver regression retains all 46 verified candidates while keeping provider-funded Paid budget separate.
Learned: Repository execution had lost the Free revolver's existing pre-effect failover semantics; general account credits and provider-funded OpenRouter budget are intentionally separate truth boundaries.
Open: This Memory correction changes the PR head, so final exact-head CI must be read again. Immutable deployment plus one fresh real Free repository mission must still prove runtime rotation/success; Paid availability still requires its separate provider-funded readback.
Next safe step: Require terminal checks on this Memory-corrected head, then deploy the exact revision and obtain fresh runtime readback before any merge claim.

### 2026-10-07 — Consolidate credential masking PRs #2197 and #2205
Status: PARTIAL — source runtime regressions verified; final-head CI pending.
Task/decision: Keep #2197; carry all provider additions and original tests from #2205 onto main 7667fccb7696b944c4953128cadb327f2b50a1f7. Preserve communication-provider and generic env suffix coverage. Limit new URL colon support to sentry_dsn; stop empty assignments crossing lines and avoid matching alphanumeric word suffixes.
Touched surfaces: src/shared/utils/crypto.ts; src/shared/utils/crypto.test.ts; Memory.md.
Evidence: Original main and #2205 source executed under Node 24 reproduced colon overmasking and newline consumption; 101 direct assertions importing the consolidated production source passed. Original PR test assertions retained; focused Vitest and required CI remain pending at publication.
Learned: Expanding one shared credential character class also expands every generic label; DSN-specific syntax needs a separate bounded rule. Underscore/hyphen env suffix matching is intentionally retained for existing provider contracts.
Open/next: Read back the published files and exact-head gates before closing the redundant draft. No merge, deployment or production-runtime verification claimed.


### 2026-10-08 — Readable mission chat and named test commands
Status: PARTIAL — source regressions passed; exact-head frontend/browser CI and live rollout pending.
Change: Bound the existing chat dock to half the panel with collapsible controls; keep route/cost disclosure outside the collapsed panel. Align the mirrored TestTool allowlist with documented unit/smoke/integration/release-gate script names and return actionable rejection guidance without granting arbitrary commands.
Learning: A non-shrinking control block can consume the message viewport; an empty untracked Tester file is not test evidence, and the supplied job log does not reveal its rejected command.
Evidence: main 8bb9b8250fc95b94cc402efa298e2725b433abd5; new tests first reproduced two failures, then 10 boundary tests (including real passing/failing pytest subprocesses and mirror parity), 36 repository execution tests, 33 evidence-gate tests and diff check passed. Added UI interaction and three phone-height browser regressions; MCP requires frontend checks in GitHub Actions. Static architecture reports are orientation only.
Open: Verify exact-head CI and deployed mobile/job behavior; original job was neither replayed nor claimed recovered. No merge or deployment in this work block.

### 2026-10-08 — PR #2213 browser interaction follow-up
Change: Open the collapsed mission controls before selecting Free/Paid in the existing endpoint browser test and close them before dispatch; preserve every request and blocker assertion.
Learning: Native details requires the same explicit interaction in browser tests as in the product.
Evidence: Release Verification 37747356213 at 55caaf7d882de158ef0be6aecd453d75754a88a0 passed typecheck, unit tests, build and all three new phone layout cases; both route-selection cases failed because the select was hidden. Final-head CI remains required before the owner-authorized merge; production recovery is not claimed.


### 2026-10-08 — PR #2217 source-map-js security review
Status: TESTED_AT_REVISION — final-head CI remains required before merge.
Change: Restore and reopen owner-authorized #2217 at 7b0d6afde9bd36c02043fd394d578124724f7fa8; retain only the RN lockfile version/URL/integrity update to 1.2.2 plus this append-only review entry.
Learning: RN is excluded from the canonical pnpm workspace and marked legacy-retired in e2e-testing.yml; green product CI is not RN build evidence. The sole RN resolution is @expo/metro-config -> postcss 8.5.22 -> source-map-js 1.2.2, satisfying ^1.2.1.
Evidence: npm ci --dry-run --ignore-scripts succeeded without lockfile changes. Downloaded 1.2.2 tarball SHA-512 matches the lockfile; all 12 runtime/type files match upstream v1.2.2 commit 0a1d334fd1e55a47df97fcd60a7915d46df3b08a. All 145 upstream tests pass against that exact npm artifact both normally and with Node 24 string-code-generation disabled. Baseline 1.2.1 reproduces invalid/oversized/nested offset failures and 531441 nested source reads versus one in 1.2.2; CSP-equivalent quick-sort checks fail 0/3 on 1.2.1. Full vulnerable-baseline suite was stopped after additional SourceNode amplification failure; no baseline pass claimed. Original-head Release Verification run 37750702232 passed typecheck, runtime tests, build/Android sync, artifact/browser smoke and integration; backend/MCP/continuity/integration-lane workflows passed.
Open/next: Revalidate the final Memory-bearing head and exact merge/main readback. No installed RN app, browser CSP deployment, or production rollout is claimed.


### 2026-10-08 — Owner-authorized PR backlog consolidation
Status: IMPLEMENTED_IN_REPOSITORY; exact final-head CI and merge readback remain required.
Change: Select reviewed fixes from #2200/#2203/#2206/#2209/#2210/#2212/#2216/#2218/#2219/#2220 on main b2e301ed164189ec42011229b559038a202982f6. Exclude Agent Zero, changed lineage/replay semantics, generated noise and the unapproved empty-file regression exemption.
Evidence: 132 focused frontend, 85 Observatory and 30 backend tests pass; frozen pnpm 9.12.2 install succeeds. Observatory counterexamples exposed and fixed source/tool/time and cross-run digest validation gaps. Preserve all 81 boundary classifications and canonical/shipping parity.
Open/next: docs/reviews/PR_BACKLOG_REVIEW_2026-10-08.md binds all 16 original heads and decisions. Merge only after final-head gates, close superseded/rejected originals and read back zero open PRs. No deployed or live-provider recovery claim.

### 2026-10-09 — Standalone Sovereign GitHub Pages marketing surface
Status: PARTIAL — isolated source and local tests; exact-head CI, merge, publication and legal approvals pending.
Change: Add `public-site/` HTML/CSS, imprint/privacy drafts, static site validator and regression suite, review and manual Pages workflows, release guide; no backend, Android or MCP mutation.
Evidence: Base `5b0d686a03989f4228d9bfcd3c48400af70590ff`; focused real-site pytest 7/7 passed and local git diff --check returned 0 (untracked paths not yet staged); publication mode intentionally blocked by missing legal and noindex markers.
Learned: A repository documentation page is not a runtime claim or a legally cleared public launch; publishing requires specific approval, release gate and independent HTTPS readback.
Open/next: Review exact PR head and GitHub Actions; complete imprint/privacy/contact and Pages Settings, obtain owner approval before merge and manual publication.


### 2026-10-10 — Native Sovott MCP Evidence-Oberfläche

Status: IMPLEMENTED_IN_REPOSITORY; gezielte Widget-Regression bestanden (5 Pytest-Prüfungen einschließlich 10 JavaScript-Host-/DOM-Randfällen), git diff --check bestanden. Bestehende Ressource/Registry um globale und Thread-Einstiege, MCP-App-Handshake, fehlerfeste Readbacks sowie Workspace-/PR-/CI-/Deployment-Ansicht erweitert; Scope- und CI-Head-Abweichungen fail-closed. Keine Merge-/Deploy-Aktion ausgeführt. CI am finalen PR-Head, immutable Release, installierte Registry und visueller ChatGPT-Host-Test bleiben separat erforderlich. Simulierter Host-Rand ist kein Runtime-/Deployment-Beweis.


### 2026-10-11 — Owner SSH console and scoped assistance
Status: IMPLEMENTED_IN_REPOSITORY; live VPS and immutable deployment evidence pending.
Change: Extend the existing protected owner HTTPS surface, MCP host broker and host command queue with SSH password/key login, verified ed25519 host keys, one shared OpenSSH transport, a fixed inspection menu and session-bound expiring/revocable assistant grants; preserve byte-identical backend mirrors.
Evidence: Main baseline a9e735d9bb4dfe296411a80057a8fee8144bac9d. Canonical SSH tests 23/23, host queue regressions 9/9 and installer contracts 21/21 passed; actual page scripts parse with Node. HTTP owner-route tests are delegated to the existing required Agent Runtime Tests because Flask is unavailable in the isolated check environment. Adapter tests are not live SSH proof.
Learned/open: Control-socket checks alone do not prove closure; closure now requires readback and removes credentials only after confirmation. Secrets never enter MCP arguments or queued jobs. Final exact-head CI, immutable image, deployment/registry/container/PatchMon readback, protected owner credential entry and real target connection remain required. Free shell commands, key passphrases and MFA are outside this first menu scope.

### 2026-10-12 — Canonical Aurion account role identifiers
Status: IMPLEMENTED_IN_REPOSITORY; local verification recorded; exact-head CI and immutable runtime release pending.
Change: Share one bounded openId pattern between the existing Aurion account-role MCP schemas and host operator: existing local handles or canonical lowercase SHA-256 OIDC identifiers. Update registry descriptions; preserve the owner intersection, write flags, host command queue, exact runtime revision, confirmation hash, fixed parameterized SQL and independent row/runtime readback.
Evidence: Main baseline a5e3d1ff29337436636210c442533b6189f47972 passed 52 focused checks. The new exported-schema/Pydantic cases reproduce exactly three OIDC acceptance failures on that preserved baseline; current focused and neighboring checks pass 183/183. Full MCP suite: 1221 passed, 12 skipped, one failed because sudo is absent; the unchanged baseline reproduces the same missing-sudo failure. No full-suite pass is claimed. Compile, diff and local 290-tool private registry checks passed; no account-role tool was executed. Boundary-ledger reconciliation preserves all 81 reviewed classifications and updates only source bindings; no new or removed candidate and no owner decision.
Learned/open: The existing role operator had a local-login input clamp even though Aurion persists OIDC users in the same canonical users table. Adapter tests and local registry inspection do not prove deployed authority or a role change. The conservative predecessor regex/description comparator remains unchanged; its semantic-compatibility result is a non-blocking advisory.
Next safe step: Verify required checks at the final reviewed head, publish an immutable merge-revision image and read back deployed MCP identity/registry before planning a role change for the exact existing canonical row. Persisted Aurion role and an authenticated Admin MCP readback remain required; no merge, deployment or production write occurred here.


### 2026-10-12 — Repair existing Aurion MCP argument transport
<!-- integration-memory: pr=2251 -->
Status: TESTED_AT_REVISION; final-head CI and deployed Aurion access remain unverified.
Task/change: Correct FastMCP call metadata for the existing Aurion proxy in `tools/sovereign-chatgpt-mcp/server.py`; add focused real registration/protocol regressions. Reuse the current host broker and Aurion authority; no DBHub service or database mutation.
Evidence: Code head `7a5d7072d641628c0e0721035c805f194339ab72`, Draft PR #2251. Baseline reproduced 14 missing-kwargs failures; candidate passed 16 new tests (including real MCP initialize/list/call with only the external broker isolated), 11 existing lane tests, 38 operator tests and diff validation. Boundary-ledger and integration-plan CI passed on this code head; final Memory-bearing head requires fresh CI.
Learned: Replacing the published input schema does not replace FastMCP's generated function validator; both metadata paths must agree while preserving omitted optionals, raw JSON strings and exact integer values.
Open/next: Full MCP CI, immutable reviewed release, installed registry/image identity and authenticated Aurion readback remain required. The live connector still reports the old kwargs error; no merge, self-update or production success is claimed.
Evidence follow-up: Full CI on 62af314e4931dab5ae51e1f5020f069a8bf5d75e passed 1237 tests / skipped 12 and failed only the source-bound review-ledger freshness test. Reconciliation preserves all 81 reviewed classifications and updates two existing server bindings; no new/removed candidates or owner decisions. All four ledger regressions now pass; the final ledger-bearing head requires a new full run.

### 2026-10-13 — Password-first VPS owner SSH console
Status: PATCHED; exact-head regression and live deploy/readback PENDING.
Task: Make the existing /owner-ssh interface usable with public VPS IP, SSH username and password, without requiring the owner to paste an unrelated CI public key or a private login key.
Decisions: Default to SSH password mode, query only the candidate ed25519 server host key without credentials, display its SHA256 fingerprint for independent comparison in the provider's authenticated VPS console, require explicit fingerprint confirmation before allowing SSH authentication, then pin the candidate with StrictHostKeyChecking=yes. Keep public-IP-only target restrictions, protected owner files, broker-only action dispatch, bounded inspection menu, expiring delegation and CI authorized_keys command restrictions unchanged.
Touched surfaces: scripts/sovereign-backend/owner_ssh_routes.py; byte-identical owner_ssh_console.py in scripts/sovereign-backend and tools/sovereign-chatgpt-mcp; backend/tests/test_owner_ssh_routes.py; tools/sovereign-chatgpt-mcp/tests/test_owner_ssh_console.py; tools/sovereign-chatgpt-mcp/README.md; Memory.md.
Evidence: Existing runtime check vps_ssh_session_status reported SSH_NOT_CONNECTED before these changes. Branch includes exact-code negative tests for private-address scanning, invalid SSH host identity and secret-free server discovery. Passing CI is required; no Hostinger SSH session, credential exchange or live VPS connection is claimed.
Learned: The line prefixed by command= in the user's authorized_keys configuration is a restricted client authorization, NOT a server host key. Requiring manual public key text in the password UI caused unnecessary confusion; server identity verification remains mandatory even with password authentication.
Open: Run exact-head CI; review and merge only after required gates. Ship the backend/host worker together and verify a real owner-authenticated password session, pinned server fingerprint, menu readback and revocation. No server SSH policy relaxation or production database operation.
Next safe step: Review the scoped PR and perform independent VPS fingerprint comparison before initial connection.

### 2026-10-13 — Keep foreground repository tool receipts nonterminal
Status: TESTED_AT_REVISION; exact-head CI and live runtime readback pending.
Change: Preserve canonical job status and blocker during foreground single-agent tool receipts, including rejected tests and pending evidence; retain normal generic-API status transitions, strict heartbeat claim fencing and byte-equal backend/deployment mirrors.
Learned: A rejected intermediate tool marked the entire running job blocked, causing its next strict heartbeat to report EXECUTOR_HEARTBEAT_CLAIM_NOT_CURRENT even though the submit claim remained unchanged.
Evidence: Main baseline fb26b9470a104b59b26ee57c64e32026bfe5f9c8; initial focused local Pytest 57 passed (new lifecycle 5, repository execution 38, repository tools 14); backend/deployment mirrors equal. MIHA-style code fault follow-up on PR #2260 exact head 793663a98a03ba522ca716d44e016bc4d48378d8: GitHub CI first runs and subsequent MCP rerun independently reproduced two backend FakeCursor contract failures and two MCP faults (boundary ledger stale SHA bindings, SSH fixture literal backslash-n). Repaired FakeCursor SQL positional mapping and cancellation-preservation regression; repaired SSH fixture newlines (29 passed, 2 skipped local). Ledger reconciliation preserves 81 classifications and proposes two SHA bindings, but application still pending clean-worktree prerequisite. Additional backend-rerun in progress; local backend routes suite cannot collect because Flask is unavailable. GitHub exact-head CI, immutable deployment and runtime canary required. No production mutation or runtime repair claimed. Follow-up in the SAME Draft PR: a bounded deterministic MIHA-inspired read-only preexecution code hunt was inserted after the real Git checkout and before permission binding/queued sovereign-local-runner execution. It verifies the exact HEAD and clean checkout, rescans source-hash-backed Janitor candidates (max 20 scans, 200 files; 5 admitted per depth; max 4 evidenced neighbors; depth bound 10), persists a private source-reference-only graph plus SHA256 receipt and independent same-job database readback; failures block before executor admission, with no public dataset export. Focused current regression: 7 MIHA + 38 repository-executor + 14 cognitive-tools = 59 passed; backend/shipping mirrors must be byte-equal. Learned: submission validation and source-grounded code diagnosis are distinct truth phases; a scan provides only static candidates, never proven runtime defects or execution approval. Merge-gate follow-up: GitHub CI Sovereign Agent Runtime Tests failed on a stale FakeCursor positional mapping; actual job_store SQL has preserve_job_state at 7, clear_blocker at 8, blocker at 9 and job_id at 10. Patched FakeCursor without changing production job-store behavior. Local lifecycle 13/13, MIHA 7/7 and repository execution 38/38 green; exact new-head CI, immutable deployment and authenticated runtime canary still required.

### 2026-10-13 — Retire n8n broker entrypoints (Issue #2261)
Change: Fail closed n8n workflow plan/apply and the legacy n8n-host-stage1 Compose plan/apply regardless of owner approval; keep unrelated Compose paths intact. Learned: The old n8n Evidence systemd listener is still required by installer and release gates, so host retirement needs a separately verified, coordinated migration; the reported compromise is not independently verified. Evidence: Live VPS 24/24 running containers retained and no running n8n container, legacy evidence unit active; safe Docker cleanup reclaimed 1,275,494,400 bytes with volumes preserved; isolated broker 22/22, host-maintenance 20/20, workflow 33/33 and Compose 35/35 tests passed. Exact-head CI, immutable deployment and host retirement/readback pending.

### 2026-10-13 — Bounded owner SSH workspace sessions
Change: Extend the existing owner surface, host queue, broker and pinned SSH transport with one revocable 900–3600-second workspace grant and repeated init/write/read/run actions; synchronize shipping mirrors and helper staging. Test code uses a non-root namespace/cgroup; source labels, file hashes, in-flight cancellation and transient-unit readbacks remain explicit.
Learned: A queued revoke cannot interrupt an occupied worker alone; a durable owner marker and live stdin lease are needed. Root inside a local user namespace is not proof that host UID provisioning or VPS namespace support works.
Evidence: Existing workspace job-6c139eea89a9, baseline 3d596ac7681bf09a2abfa0855b16891d1ef2662e; focused workspace 29/29 and SSH/MCP registration 35/35 (2 skipped) pass on the candidate, HTTP owner routes 16/16 pass in an isolated Flask test environment; git diff check and mirrored SSH/contract readback pass. Real process tests cover repeated Python runs, timeout, output bounds, path/link denial and host-abort child termination. Final-head CI, installed helper/registry, actual VPS grant, cgroup/namespace/resource canary and Aurion incident repair remain pending; no runtime completion or production rollout is claimed.

### 2026-10-13 — Read the installed MCP over its actual HTTP endpoint
Change: Replace duplicate-server installer surface/snapshot probes with a bounded loopback MCP client; retain declared counts, scoped required tools, broker identity/hash, complete schema registry and both widget-domain checks. Learned: the first workspace rollout failed at verify_live_tool_surface_and_widget_domain with exit 137; OOM is not independently proven. Recovery exposed an older control plane, so GitHub-App workspace preparation became unavailable. Evidence: PR #2264 merged at 82c75e834f79c5242a441a77b9c8b40fcbbb3048; matching backend digest is healthy, MCP update failed. The replacement client passes 14 real SDK HTTP tests locally and in existing isolated workspace job-6c139eea89a9; separate-client peak RSS 64,716 KiB, no launcher/server import. Full installer collection lacks PyYAML in the restored host environment; final CI and actual installer/VPS workspace readback remain required. No successful workspace grant/run or Aurion repair is claimed.


### 2026-10-14 — Remove retired Agent Zero from coordinated release evidence
Change: Remove the obsolete Agent Zero mount inspection and Compose recreation path; bind read-only workspace evidence to the same sovereign-backend container snapshot used for revision/digest parity, and require its canonical bind mount and workspace UID/GID configuration in the signed receipt validator. Learned: release run 38474572031 attempt 3 failed on the retired Agent Zero container while backend/MCP were already current at 7a8d8deebedac95b675bc38104ffc5cc2bce005d; retired runtime repair must not be a release prerequisite. Evidence: workspace job-d2b962bfc7c4; new runtime regressions reproduced failure before repair, then reconciler suite 44/44 passed. Four genuinely SSH-signed invalid-workspace receipts were incorrectly accepted before the validator fix and rejected after it; eight local receipt tests pass. Existing root/sudo integration cannot run in these isolated environments and remains an exact-head CI requirement. CI, immutable installation and independent target readback still pending; no runtime completion or Aurion repair claimed.


### 2026-10-14 — Preserve SSH workspace failure evidence and cleanup
Change: Keep transient-unit stop and independent state readback in the controller's unconditional cleanup path; validate unit receipts and expose only fixed failure families through the existing console, with byte-equal shipping mirrors. Learned: after connector refresh, a real same-grant VPS write/read produced matching hashes at main 2e1d958b866c648bca2df48ad4edb1e8d26e095e, but program execution returned only a generic blocked result. Inspection found controller timeouts skipped cleanup and wrapper errors lost their causal family; neither finding alone establishes the live failure's root cause. Evidence: two regressions failed on the original target_action path before repair; 41 workspace and 38 console tests pass, with two OpenSSH checks unavailable in the isolated MCP environment. Missing bubblewrap now blocks before unit admission so a cleanup failure cannot hide that prerequisite; stale-hash refusal and a second hash-bound write/read also pass on the real VPS. Exact-head CI, immutable installation and a new real VPS execution/termination canary remain required; no completed Aurion repair or live workspace execution is claimed.


### 2026-10-14 — Verify VPS execution and preserve timeout receipts
Change: Separate the workspace execution deadline from the systemd watchdog by a bounded three-second receipt/termination margin; keep canonical and shipping helpers byte-equal and retain the real VPS canary fixture. Learned: live dbafe4ebdc8a25560d482612ecdc6885ad7f11a7 execution was blocked by missing bubblewrap; the existing PatchMon package lane installed bubblewrap 0.6.1 (run 754cf73e-d4c0-4f39-909a-5f4cb6a92e5d completed). Python and Node then ran as UID/GID 65534; eight isolation checks passed and independent Python/Node file hashes matched. A two-second timeout stopped its child and unit, but the same-time systemd watchdog erased the supervisor receipt. Evidence: new deadline regression failed before repair; 42 workspace and 38 console checks pass (2 OpenSSH checks skipped locally); live Python marker SHA256 1c5d29f887d43dce93897061320707cefb398e6cbd3ebe8fac4deea471b8c3cc. Exact-head CI and post-install timeout receipt remain required. PatchMon network drift and Aurion memory/auth work remain open; no complete release or Aurion repair is claimed.


### 2026-10-12 — Aurion broker configuration after PR #2251 runtime readback
Status: BLOCKED for authenticated Aurion completion; installer follow-up locally tested, final-head CI and deployment pending.
Change: Preserve explicitly configured Aurion Admin MCP settings and the protected access-token file reference in the existing host-broker environment projection. Raw access tokens remain excluded; no new registry, service, database, credential or authority is created.
Evidence: PR #2251 merged as c6dad9c404381128ace0ad94dca5377e6de2be58; merge-head MCP CI passed 1238 tests with 12 skipped. Running MCP image digest sha256:4a848d29af8863e4c256405aa5224ef3f5a70f5834e8d75b64252ee4d3632fa3 and installed 290-tool registry were independently read back. Live empty-object Aurion calls reach the broker but return AURION_ADMIN_ACCESS_TOKEN_MISSING. The actual installer projection reproduced six failures; the minimal allowlist correction passes all eight new executable projection tests plus 77 neighboring argument/protocol, lane, operator and owner-input installer checks.
Learned/open: Successful argument transport is not authenticated Aurion success. Coordinated release run 38208625577 deployed the immutable MCP/backend images but its receipt fails first at agent_zero_workspace_mount because agent-zero-xrev-agent-zero-1 is absent; existing PatchMon network drift is an additional unresolved finding. A protected valid Aurion OAuth credential and final-head release/runtime verification remain required. No runtime completion or remediation of unrelated fleet drift is claimed.

### 2026-10-14 — Reconcile Aurion broker projection with current main
Change: Resolve PR #2252 against main 331187583d0d55b26ad4f29706057fcca54d1fa4 while preserving all newer SSH/release code and both append-only memory histories; retain only the original five configured Aurion settings in the broker projection. Learned: current main still reproduces six projection failures and live Aurion readback still reports AURION_ADMIN_ACCESS_TOKEN_MISSING; forwarding configuration does not establish credential existence. Evidence: 8 projection, 11 lane, 38 operator and 21 installer tests pass on the exact unchanged current installer plus the original scoped patch; diff check passes. Final merge-head CI and authenticated post-deploy readback remain required; PatchMon network drift remains unresolved.


### 2026-10-14 — Bound Redis dependency evidence before network repair
Change: Extend the existing PatchMon inventory with recognized Redis endpoint matches and a separate established-TCP snapshot from fixed proc files in the identity-checked Redis container; no credentials, URLs, Redis data, generic commands or network mutations are returned/performed. Learned: network membership alone cannot establish service dependency, and an empty point-in-time/configuration result never authorizes detachment. Evidence: baseline c5622084f369d10c5d2c51c2fb8fc08f94d4b031; 17 new dependency regressions and 11 existing operator tests pass, diff check passes. Existing installed SSH timeout canary independently returned TIMEOUT/255, stopped its unit/child and allowed a subsequent unprivileged run. The candidate's extra VPS source-transfer check was blocked by the existing secret-argument gate; no bypass or candidate host-runtime success is claimed. Exact-head CI, immutable deployment and live Redis consumer readback remain required; PatchMon topology, Aurion OAuth credential/configuration and memory stabilization remain open.


### 2026-10-14 — Guard PatchMon topology migration and preserve persistent volumes
Change: Extend the existing managed Compose plan/deploy path with state-bound topology confirmation, explicit internal-v2 network ownership checks, four-service-only recreation, named-volume readback and an in-process previous-template rollback; retain old networks and all data volumes. Unresolved/foreign Redis consumers and network memberships fail closed before credentials, templates or containers are changed.
Learned: Live PatchMon already uses its own Redis; 11 observed connections came from its server, but Aurion REDIS_URL remains OTHER_OR_UNRESOLVED and Redis has four foreign network attachments. That snapshot cannot authorize detachment. The new pre-write regression fails on baseline 989d1d0c4a6cf4a60967142405fcf303329db579 and passes on the candidate.
Evidence: Isolated workspace job-191815e55a4a; 12 migration, 35 managed Compose and 11 PatchMon operator tests pass (58 total). Read-only architecture snapshot 5b1cdeaf716b38afc569c60a7cd5d1104c010ada31310ad34f7515b5689d7784 and drift/backend assessments reviewed as static candidates only. Earlier same-session recovery independently verified MCP/broker/worker and immutable MCP digest sha256:6e2f7cbcca673775cec9fa934a994edf10a39b532217601b4c155eddabdbc317; that is not candidate migration evidence. Hostinger VPS tools remain unavailable despite nine registered connector modules. No production network, Redis data or volume was modified by this work. Exact-head CI and real Docker migration/rollback remain unverified; live consumer/configuration review blocks applying the candidate. Next: review the Draft PR, resolve the foreign Redis dependency evidence, then require explicit exact-head merge authority, immutable installation and independent topology/volume/HTTP readback.

### 2026-10-15 — Extend provider credential-label redaction (PR #2278)
<!-- integration-memory: pr=2278 -->
Status: IMPLEMENTED_IN_REPOSITORY; exact final-head CI and merge readback remain required.
Change: Extend the existing label-based secret masker for Linear, DataDog, Algolia and Supabase key, secret and token assignments; add focused synthetic regressions without introducing real credentials.
Learned: Provider-specific labels can bypass generic naming when product logs preserve the label, so the canonical redaction regex and its executable examples must advance together.
Evidence: Code head 117736c21be5f57a1a135aa71c0bee5b7f1251ba passed Release Verification, Sovereign Agent Backend, Sovereign ChatGPT MCP, Sovereign Continuity Evidence and Integration Plan Lane Gate; the final Memory-bearing head requires fresh exact-head CI.


### 2026-10-20 — Pin ChatGPT MCP SDK 1.30.0 (PR #2304)
<!-- integration-memory: pr=2304 -->
Status: CI_VERIFIED repository candidate; deployment and running-registry parity remain unverified.
Change: Pin `mcp[cli]` from 1.28.1 to 1.30.0 in the canonical Sovereign ChatGPT MCP requirements.
Learned: The 1.30.0 redirect and OAuth validation changes require immutable deployment plus protocol and registry readback before any runtime claim.
Evidence: Exact code head `c5c67bfa5d33cc1fdab357d2a66a720ef70bdadd` had 48 terminal checks with 27 success and 20 intentional skips, no failed or pending check, and no unresolved review thread; this Memory-bearing head requires fresh exact-head CI before merge.


### 2026-10-20 — Pin GitHub Patch MCP SDK 1.30.0 (PR #2305)
<!-- integration-memory: pr=2305 -->
Status: CI_VERIFIED repository candidate; deployment and running-registry parity remain unverified.
Change: Pin `mcp` from 1.28.1 to 1.30.0 in the isolated Sovereign GitHub Patch MCP lockfile.
Learned: Same-origin redirect enforcement, idle-session expiry and OAuth issuer validation are behavior changes; runtime compatibility requires immutable deployment and registry/protocol readback.
Evidence: Original exact code head `186fdfd7c80c8a4804d2937ecd8eaaa71c422b7f` had 32 terminal checks with 22 success and 9 intentional skips, no failed or pending check, and no unresolved review thread; this rebased Memory-bearing head requires fresh exact-head CI before merge.


### 2026-10-20 — Pin Sovereign Toolchain MCP SDK 1.30.0 (PR #2306)
<!-- integration-memory: pr=2306 -->
Status: CI_VERIFIED repository candidate; deployed toolchain parity remains unverified.
Change: Pin `mcp` from 1.29.0 to 1.30.0 in the isolated Sovereign Toolchain lockfile.
Learned: The maintenance update tightens redirect and OAuth issuer handling and expires idle sessions; operational compatibility must be established by immutable deployment and protocol readback.
Evidence: Original exact code head `348d5014129a6a0dcd2e13f95785c4b962633098` had 34 terminal checks with 24 success and 9 intentional skips, no failed or pending check, and no unresolved review thread; this rebased Memory-bearing head requires fresh exact-head CI before merge.


### 2026-10-20 — Isolierter Aurion-Login-Signaturpfad (PR #2314)
<!-- integration-memory: pr=2314 -->
Status: IMPLEMENTED_IN_REPOSITORY; tatsächlicher Gradle-Export, Signatur und Live-Login noch unbestätigt.
Änderung: Fest gepinnter Aurion-Build ohne Release-Secrets; separater, auf die Owner-Identität begrenzter SDK-Signaturjob ohne Aurion-Checkout, mit zusammengehörigem Secret-Satz, aktueller App-Link-Prüfung und unabhängig heruntergeladener APK-Prüfung.
Erkenntnis: Ein Artefakt-Hash bindet Bytes, ersetzt aber weder die direkte Zertifikatsprüfung noch die Trennung von Build-Hooks und wiederverwendbarem Schlüssel.
Evidence: Zehn Tests der tatsächlichen Workflow-Verträge bestehen lokal, inklusive falschem Zertifikat, veralteter Revision, HTML-/widerrufener Domainzuordnung und Zusatzberechtigung; SDK-/HTTPS-Adapter sind ausschließlich Tests. Shell-, JavaScript- und Python-Syntax geprüft. Final-Head-CI und produktiver APK-/Gerätenachweis bleiben erforderlich. Aurion-App-Link-PR #1090 wurde separat als 7ac274ba1305f155e10fdb9223de874e93fb6f5e gemergt; Live-Auslieferung noch ausstehend.

### 2026-10-23 — Aurion signed Login revision refresh (research candidate)
Status: PARTIAL; exact-head CI and signed APK remain unverified.
Change: Re-pin build checkout and isolated signer to Aurion merge `410babd16f881bb36c2509b46d196c005e8565ca`; add regression requiring identical source revision in all three locations.
Learned: Green checks on previous Signier-PR #2327 do not establish currency with newly merged Godot map code; pinned revision and owner-only signer remain separate contracts.
Evidence: Aurion PR #1129 merged and read back `410babd16f881bb36c2509b46d196c005e8565ca`; before merge exact PR head `8086e9126ce07b3935d2c751ac894a48517ad56e` passed Godot, Android preview artifact, determinism and memory-contract CI runs 39877871513/39877871674/39877871739/39877871721. New Sovereign draft still needs fresh CI and review. No signed APK or device login proven.

### 2026-10-23 — Aurion SDK parser fix signer source pin
Status: IMPLEMENTED_IN_REPOSITORY; new exact-head CI and real signing run pending.
Task: Re-pin protected owner-only Aurion Login build to the Godot SDK metadata parser fix after real failure in workflow 39886214133.
Decisions: Keep build checkout, expected revision and isolated sign job fixed to Aurion PR #1131 merge `c64d9c4d1337b02c7a3662df1cd8733d190e90d0`; keep secret isolation, signature checks and Android association unchanged.
Touched surfaces: `.github/workflows/aurion-godot-login.yml`, `scripts/test_aurion_login_workflow.py`.
Evidence: Aurion exact-head PR #1131 had seven successful checks including Godot runtime and Android Preview; merged SHA independently read back on Aurion main. Earlier signing run 39886214133 failed on SDK metadata and published zero artifacts. Local Sovereign tests and new CI pending.
Learned: Source pin must advance as one coherent revision across build, checkout and signer before a protected dispatch.
Open: Exact-head PR review and CI; new owner-dispatched signing run; signed artifact and Samsung Tab A9 verification.
Next safe step: Merge only after CI, then launch owner-only workflow and inspect actual APK and certificate.

### 2026-10-23 — Aurion generated-manifest fix and owner merge signing trigger
Change: Pin checkout, unsigned build and isolated signer to reviewed Aurion merge 9e8c85938408a1f573529a6a4141a19048b47fe9; allow only main pushes changing this workflow to request signing, retaining the exact owner-ID/triggering-owner guard and manual dispatch.
Learned: A GitHub-App dispatch is correctly refused by the owner guard; an authorized owner merge can execute the same isolated lane without relying on browser availability. A patched template alone does not prove the packaged Android callback.
Evidence: Aurion PR #1144 causal-red Android 39992835000 then exact-head green Android 39994003802 and Godot 39994004001; independent unsigned artifact/manifest readback and all Aurion final gates passed. Thirteen local workflow contracts pass, including exact three-source pin and narrowly scoped trigger/owner guards. Exact-head Sovereign CI and the actual signed artifact/certificate/device remain pending.


### 2026-10-23 — Secret-free Aurion native-auth configuration readback
Change: Extend the existing private-owner status of the canonical Aurion container with only source/image-bound release-flag and state-seal-key validity predicates; keep every other container/caller on the original state-only contract.
Learned: A native start POST returning503 even for an invalid body fails before request validation and before any OAuth provider call; healthy containers and historical schema receipts cannot identify the effective release flag or key.
Evidence: Real APK device report and valid/invalid live POSTs reproduce NATIVE_AUTH_CONFIGURATION_UNAVAILABLE; current DB control-plane readback succeeds and historical production schema0075 matches. New broker contracts first failed (22 failed/2 passed), then24 passed;22 neighboring broker tests passed. Exact-head CI, immutable broker installation and real configuration readback remain required; no Aurion runtime setting or secret was changed.

### 2026-10-23 — Begrenzte Native-Auth-Reparatur vorbereitet
Änderung: Draft #2341 ergänzt planbezogene Owner-Einmalfreigabe, Host-Worker-Reparatur, Same-Image-Rücknahme und synchronisierte Mirrors. Erkenntnis: Healthcheck braucht eine echte Startfrist; Bearer-Login, dauerhaftes Enqueue und vollständiger env-Vergleich gehören zur Sicherheitsgrenze. Evidence: 63 lokale Regressionen; Code-Head `1ba3e4f6`: MCP-CI 1444 bestanden/12 übersprungen einschließlich Container/Registry, Backend-CI 1468 bestanden/1 übersprungen plus separater Test. Quellen an Aurion `7a4d28a1` nur gelesen; Fixtures sind keine Live-Evidence. PR #2341 inzwischen als `f386faee` gemergt und Backend/MCP-Images live bestätigt; koordinierter Runtime-Beleg fehlgeschlagen, Aurion-Reparatur und Gerätefluss UNVERIFIED. Diagnose-Draft #2342: explizite Allowlist erhält lesende Host-/Broker-Ablehnungscodes bis zur UI, unbekannte Fehler bleiben redigiert; 66 lokale Regressionen einschließlich tatsächlicher Core-/Broker-/Route-/Seitencode-Pipeline mit IO-Fixtures bestanden. Keine erneute Live-Plananfrage, kein Merge oder Deploy dieses Folgefixes.

### 2026-10-24 — Kanonischer Native-Auth-Routing-Default
Änderung: Fehlendes/leeres AURION_DATABASE_NETWORK übernimmt ausschließlich den gepinnten Promoter-Default; zehn wertfreie Routing-Untercodes durchlaufen die bestehende Allowlist bis zur UI. Erkenntnis: Der Vertragsfehler ist lokal reproduziert, seine tatsächliche Live-Auslösung bleibt UNVERIFIED. Evidence: 70 lokale Regressionen einschließlich Default-, Netzwerk-/Receipt-Identitäts-, Redaktions- und Mirror-Prüfungen bestanden; Ledger ohne Befund, keine Produktionsänderung.

### 2026-10-24 — Signierte Aurion-APK mit korrigierter JNI-Brücke
Änderung: Drei bestehende Signierworkflow-Pins und ihr Vertrag binden Aurion-Merge `24a1e4077ce4a5584b20ceeaf533fa417c8575a9`; die inline Gradle-Bereinigung übernimmt begrenzte ENOTEMPTY-Wiederholungen. Owner-Gates, Build-/Signierisolation und bestehendes Zertifikat bleiben erhalten.
Erkenntnis: Ein unveränderter Signier-Retry hätte erneut APK `9e8c8593` gebaut; dieser Main-Push startet auch die ausdrücklich freigegebene Backend-/MCP-Releasekette.
Evidence: Aurion #1151 auf exakt `7038453b` unabhängig geprüft und vollständig CI-grün; SHA-gebunden gemergt und Merge zurückgelesen. Pin-Vertrag zunächst kausal rot, danach 13 lokale Workflow-/Signatur-/Artefakt-Verträge bestanden. Signierte APK und produktiver Backend/MCP-Readback bleiben bis tatsächlicher Ausführung UNVERIFIED; kein zusätzlicher Aurion-Serverrelease.

### 2026-10-24 — Sovereign Workspace-Kapazitaetsbremse (Draft)
Änderung: Atomare, pro Host-Workspace-Root gemeinsame Provisionierungs-/Clone-Sperre, 20-%-Speicherreserve, max. 12 Workspaces, Admission vor GitHub/DB, Symlink-Cleanup-Schutz; kanonische Deployment-Mirrors. Erkenntnis: Der produktive VPS liegt bei 91,52 % Auslastung (380790353920/416055988224 B; 35265634304 B frei); bisherige Job-Klone besitzen keinen belegten Auto-GC. Attribution des Speicherverbrauchs an Klone ist UNVERIFIED. Evidence: Host-Broker Snapshot sha256:3f924742acfaee057923c270ad00a66c92eda8eaf396365878829488a3f667f5; 9 lokale Guard-Vertragstests PASS (externe Runtime-/CI-E2E nach PR offen), keine Host-Loeschungen oder Deployments. Folge: Erst CI/Host-Readback und gezielte Cleanup-Evidence, dann Produktivfreigabe.


### 2026-10-26 — Owner-bound freie VPS-Shell in Sovott v2 (Draft)
Status: TESTED_AT_REVISION; exact-head CI, merge, immutable deployment and chat exposure remain unverified.
Task: Extend the canonical owner SSH console with explicitly selected free-form VPS shell commands.
Decisions: Reuse host-key-pinned OpenSSH connection, root-only owner credential storage, broker/host-command queue and owner grants. Shell grant is isolated from inspection/workspace grants, expires in 60–900 seconds, and is revocable. Commands are capped at 8192 UTF-8 bytes and 300 seconds, run with the SSH user's actual privileges, never auto-escalate, and return exit code and redacted bounded output but not target-system success. No automatic host action or blanket production privileges.
Touched surfaces: canonical and backend mirror owner_ssh_console.py and command_contract.py; MCP server.py, broker.py, protected owner UI, SSH regression tests.
Evidence: isolated workspace job-10abdb575a71 from main dbd4f1938a44b00ecc8d2d78d4e6007418bf6d40; RED 11 failed/41 passed/2 skipped before the implementation; GREEN owner console 52 passed/2 skipped, workspace 42 passed, Python backend_compile and git diff --check pass. No live VPS commands, no secrets or deployments performed.
Learned: A registered MCP tool is not necessarily exposed by the ChatGPT connector; the new capability needs end-to-end registry exposure readback after immutable deployment. Arbitrary shell output can contain unexpected secrets beyond static redaction patterns; operators must avoid commands dumping secret material. Revocation prevents new/ongoing supervised commands but cannot guarantee rollback of completed remote effects.
CI repair: GitHub run 40349729127 observed 9 failed / 1456 passed / 12 skipped. Corrected exact schema count expectations for one additional vps_ssh_shell tool in installer, workflow and installer-contract tests; preserved the 82 reviewed LLM boundary classifications during deterministic SHA/line rebinding, new ledger SHA-256 f1fd6daf76fb642585190ec370f6cda83e4cf13bf4875117b1cedd4eae7f9101. Local focused MCP neuro installer contract 15 passed and boundary ledger 4 passed after remediation; fresh full CI required.
Open: exact PR/CI, full MCP regressions, live MCP registry and ChatGPT tool exposure, owner-specific SSH grant and harmless end-to-end canary.
Next safe step: review draft, resolve checks, merge and deploy only via existing evidence-bound immutable process.

### 2026-10-27 — Command-bound Sovott SSH shell hardening
Status: PARTIAL; PR #2366 Draft/open, working-tree changes for unresolved review findings not yet pushed; no merge or deployment.
Task: Harden PR #2358 free-form SSH actions while preserving owner-approved VPS command capability.
Changes: One-use approval bound to exact UTF-8 command digest, timeout, SSH-profile digest and full source revision; consume before execution, recheck revocation/profile/revision, close stdin, discard stdout/stderr bytes, metadata-only receipts. New working-tree patch puts each command in an execution-ID-named remote systemd scope, kills and verifies that cgroup on completion/interruption, records supervisor PID/start ticks and recovers orphaned executions. Owner UI now selects 30–300 second timeout. Unsupported/unverifiable systemd supervision fails closed.
Evidence: Base `66b703c366762f1c107fcf1e721cc3d76ad0cfaf`; prior reviewed PR head `af9fb4e3fe2585c2d3716630ff0a6330923ae8a7`. At prior exact head, all required CI passed, including Agent Backend run 40515347047, Release Verification run 40515346972, Revision Guardian and MCP Operator. Current working-tree MCP pytest 60 passed/2 skipped; backend compile and `git diff --check` pass; canonical/backend mirror mismatch 0. Automated review at prior head left P1 remote-process-tree, P2 timeout-UI and P2 orphan-recovery findings; working-tree patch addresses them but has no exact-head CI/re-review yet. Backend local pytest cannot collect because Flask is absent. Production registry already lists `vps_ssh_shell`; active source revision `9341b5151b9476e95186a03e6ee3deb5fd8cdfa9` has no verifiable image digest. No production shell command was invoked.
Learned: Killing the local SSH client's process group does not terminate remote descendants; local transport tests alone do not prove remote containment. Finite output redaction is insufficient, so shell output remains discarded.
Next safe step: Push these changes as a Draft PR update, obtain exact-head CI and review, then independently bind immutable deployed image digest to the runtime registry before any shell use.

### 2026-10-27 — Korrektur: SSH-Shell-Merge und Folge-Review
Status: PARTIAL; SSH-Korrekturen lokal getestet und exakter Folge-Code-Head CI-grün; frische Reviews sowie CI nach diesem Memory-Update stehen aus.
Task: Korrigiert den vorangegangenen Zwischenstand nach Merge von PR #2366 und nachgeliefertem finalem Codex-Code-Review.
Quellrevision: PR #2366 Head `da56fe28af5cf7884b643653f31f1ab40c8d83e0`, Merge/Main `3ecdcc6a22d1b04853a1bfebde595db9e2fa3633`. Alle am exakten PR-Head gelisteten CI-Gates sind terminal erfolgreich, einschließlich MCP-Operator und Revision Guardian.
Review: Die nach Ready gestartete Code-Review meldete nach Merge vier weitere Befunde: Revoke/Grant konnten verwaiste Scope-IDs löschen; systemd Scope/cleanup nutzte den System- statt SSH-User-Manager; Owner-Preview akzeptierte Unicode-Format-/Steuerzeichen; Status führte Remote-Recovery und Schreibzugriffe trotz Read-only-Vertrag aus. Der Security-Review meldete keine Findings. Die vier Befunde sind im Folge-PR #2368 adressiert; ein frischer Review des Folge-Heads steht noch aus.
Korrekturstand: Status ist reine Projektion; Recovery läuft unter exklusivem Worker-Lock. Revoke/Grant stoppen und verifizieren den Remote-Scope vor Zustandswechsel und fail-closed bei unbestätigtem Stop. Scope/cleanup zielen auf systemd --user. Unicode-Format-/Steuerzeichen werden vor Owner-Bestätigung und serverseitig zurückgewiesen.
Tests/CI: Gezielter MCP-Pytest 64 bestanden/2 übersprungen; Backend-Compile, `git diff --check`, Mirror-Diff 0 und Secret-Triage 0. Folge-PR #2368 Code-Head `5bccd9c35f258e6f76c2ecca04d276394eec0041` hatte alle erforderlichen CI-Gates terminal grün, einschließlich MCP, Agent Backend, Release Gate und Revision Guardian. Ein zuerst fehlgeschlagener Release-Gate-Contract-Test erwartete den nicht-direkten Public-Site-PR-Runner entgegen dem unmittelbar folgenden Contract; Assertion korrigiert, erneuter exakter Head grün. Das aktuelle Memory-Update erzeugt einen neuen PR-Head; dafür ist CI erneut erforderlich.
Deployment: Nicht durch diese Arbeit ausgelöst. Kein produktiver Shell-Aufruf.
Runtime-Readback: Live Registry meldet 295 Tools und listet `vps_ssh_shell` als external-write/destructive/open-world; Snapshot `e1d65f582d2b614920066198dad57d4399f74f01ab1e8359d79552e58e4b076d`. Runtime-Resolver meldet Revision `9341b5151b9476e95186a03e6ee3deb5fd8cdfa9`, jedoch keinen verifizierbaren unveränderlichen Image-Digest. Implementierungszuordnung bleibt ungeklärt; Shell nicht aufgerufen.
Nächster sicherer Schritt: Memory-Update in PR #2368 am neuen exakten Head erneut verifizieren, dann ready markieren und unabhängige Code-/Security-Review plus Owner-Freigabe abwarten. Vor Shell-Nutzung Runtime-Image-Digest, Quelle und Registry unabhängig binden.

### 2026-10-28 — SSH-Broker: Quellrevision weiterreichen
Änderung: Der MCP-Installer projiziert die bereits imagegeprüfte `SOVEREIGN_SOURCE_REVISION` in die bestehende Broker-Umgebung; zwei Regressionen prüfen Managed-Precedence und fehlende Revision.
Erkenntnis: Ein harmloser Shell-Versuch endete vor Ausführung mit `Exact MCP source revision is unavailable`; der installierte Broker nutzt eine eigene Umgebung, und die vorherige Installer-Projektion ließ das Revisionsfeld aus. Die tatsächliche Runtime-Ursache bleibt bis zum Deployment-Readback zu verifizieren.
Evidence: Basis `7113bbf77043addc54c24fdb74c970604fec7a6c`; Test zuerst 1 fehlgeschlagen/9 bestanden, danach 10 bestanden; benachbarte SSH-Regression 64 bestanden/2 übersprungen; `git diff --check` bestanden. Aktive SSH-Workspace-Datei getrennt geschrieben/zurückgelesen und Python 3.10.12 ausgeführt. Keine produktive Shell, kein Merge, kein Deployment. Toolexponierung 295/295; Aurion-Admin-Aufruf meldet fehlendes Zugriffstoken.
Offen: Exact-Head-CI und Review, Image-/Quellrevision binden, freigegebenen Rollout und echten Shell-Canary getrennt nachweisen; unbegrenzte Shell-/VPS-Rechte und Godot-Editorintegration sind dadurch nicht hergestellt.
Nachtrag dieses Arbeitsblocks: `workspace_lifecycle.py` wird im Docker-Image und in der VPS-Installer-Kopierliste ergänzt. MCP-Registry und Snapshot-Prüfung akzeptieren auf Wunsch mehr als 1000 Werkzeuge, Readback paginiert ohne künstliche Mengenobergrenze; Installationszählungen sind Mindestwerte, keine Obergrenze. Tests mit 1100 Werkzeugen einschließlich FastMCP-Argumentvalidierung, fehlender Mindestmenge und rückwärtskompatibler Schemaerweiterung bestanden. Veraltete PR-Readback-/Workspace- und Backend-st_size-Testfixtures wurden aktualisiert. Gezielte Suiten: Packaging 21, Installation 15, Registry-Readback 16, Governance 23, PR-Flow 11, Backend-Fixtures 15, Broker-Umgebung 10 bestanden. Die nachgeführten 82 Ledger-Klassifizierungen und vier Ledger-Tests bestehen. Die Änderungen sind noch nicht deployed; exakte CI bleibt offen.

### 2026-10-28 — Wiederverwendbare Owner-SSH-Sitzung
Auftrag: Einmalige allgemeine Freigabe für auf VPS `46.202.154.25` angewiesene Arbeiten, ohne Einzelbestätigung je Shell-Befehl.
Änderung: Nach authentifizierter Owner-SSH-Verbindung erhält dieser Host eine wiederverwendbare Shell-, Inspektions- und Workspace-Freigabe; optional ohne anwendungseigene Sitzungs- und Befehlstimeouts. Shell-Aufträge bleiben ohne Claim-Wartefrist in der Host-Queue und ihr Ergebnis ist per Request-ID abfragbar; Ausgabe ist in Seiten und binär abrufbar. Betriebsprofil und Installationsprüfungen kennzeichnen die Shell-Ausnahme explizit; zwei interne Registry-Konsumenten und der alternative Installer akzeptieren mehr als 1000 beziehungsweise die tatsächliche Werkzeugzahl; der Installer erkennt die erweiterten Shell-Argumente als rückwärtskompatibel. Runtime-Status weist Shell und mögliche geschützte Ausgabe im privaten Owner-Modus aus. Andere Hosts behalten ihr bisheriges Verfahren. Client-, Netzwerk-, Host- und Plattformgrenzen bleiben.
Evidence: Basis `948066801b5ccc3b02c73eb332137249f88912cb`; vorbereiteter Workspace `job-8552e80b4624`. Lokale Tests: SSH 70 bestanden/2 übersprungen, Betriebsprofil 29, Installationsvertrag 21, Neuro-Installer 16, Neuro-Teaching 86 und Toolchain 7 bestanden; Backend-Compile und Diff-Check erfolgreich. Backend-Routen-Pytest lokal wegen fehlendem Flask nicht sammelbar. PR-CI und Live-Shell-Readback stehen aus.
Runtime: Vorheriger PR #2378 ist gemergt und MCP-Self-Update meldet obige Basisrevision; die hier beschriebene Folgeänderung ist noch nicht deployed. Echtes Shell-Verhalten, Backend-UI, Chat-Connector-Schema und Godot-Anbindung bleiben gesondert nachzuweisen.

### 2026-10-28 — Aurion G21 real Login package asset provenance (PR #2377)
Änderung: Die Owner-only Aurion-Login-Pipeline importiert jetzt die tatsächlichen Git-gepinnten 3D-GLB-/Scene-Assets über `stageAssetProject`, bindet das Asset-Manifest an den Android-Export, prüft mit echter Godot-Importausführung `verifyStagedAssetImports` und liest die tatsächlich im unsigned Login-APK verpackten Assets mit `readApkAssets` zurück. Separater Sign-Job bleibt ohne Code-Checkout, mit unveränderten Owner-, Keystore-/DAL-/APK-SHA-/Paketgrenzen. Erkenntnis: Der vorherige inline Builder kopierte nur das rohe `godot-client`-Verzeichnis; dadurch waren in Aurion vorhandene generierte G21-3D-Ressourcen nicht revisionsgebunden geprüft. Evidence: TDD-Test im Draft-PR #2377 am RED-Head `28c4df84acf1801a04ad0868c10cd81cdc2f1ffd`; Aurion-Quelle jetzt dreifach auf revisionsgebundenen G21-Entwicklungsmerge `9496956832db83d94d817d0f403b18d954d3486f` gepinnt (identischer Git-Tree `cc6d12bfd3385acb7ae50e5c2d4c5a65580b8c9e` zum geprüften PR-Head `db04ceee0397bb8c45f0badc81e8018c4904b85a` mit 13/13 erfolgreichen PR-Workflows). Sovereign eigener Signier-PR und CI noch in Prüfung; bisher nur Release Verification der vorigen Sovereign-Revision bestanden, MCP-Lane getrennt rot. Echter owner-signierter APK-Artefakt-Digest, Live-DAL, Login und Tablet-Abnahme UNVERIFIED. Keine Signierung, kein produktiver Login und kein Deploy durch diese Änderung.
Nachtrag 2026-10-28: Der MCP-CI-RED-Lauf 40688271228 (exakter Head 48f9ac565f61b4fc2efcc6de9a867cc15f6a57ce) meldete 12 failed, 1470 passed und 12 skipped. Die +2 Tool-Differenz gegen die historischen Registry-Counts wurde auf die separat nachregistrierten lokalen `workspace_inventory`/`workspace_cleanup` zurueckgefuehrt (Revision 3ecdcc6a22d1b04853a1bfebde595db9e2fa3633 -> main 7113bbf77043addc54c24fdb74c970604fec7a6c); der Testvertrag behandelt beide explizit als additive Tools und prueft die destruktive Klassifikation von Cleanup. Alte Predecessor-Hash-Invariante bleibt unveraendert; unbekannte Tools bleiben verboten. Die neuen Code-, Installer-, Workflow- und Test-Checks sind bis zur exakten Head-CI UNVERIFIED. Separat offen: LLM Boundary Ledger Drift und GitHub Owner-Signierung/Live-DAL/Tab A9; kein Merge, keine produktive Wirkung.


### 2026-10-29 — Aurion Login signing candidate reconciled with Sovereign main
Änderung: PR #2377 mit dem Sovereign-Hauptstand b6c3ef60d7b58f889e43831056db61bdfbb2f122 im isolierten Arbeitsstand zusammengeführt; ausführbaren Installer-Modus, die gemeinsamen SSH-/Workspace-Schutzprüfungen und beide Memory-Historien erhalten. Der bestehende Review-Ledger wurde für zwei unveränderte Funktionsanker nach der Tool-Annotationsänderung neu gebunden.
Erkenntnis: Der bisherige PR-Head eea83587fd8db7421d967a51bf0cacd77763b7ec scheiterte in MCP-CI an Installer-Modus, veraltetem Ledger und Workspace-Testdaten. Live-Domain-Association liefert für das Login-Paket den erwarteten Zertifikat-Fingerprint; dies ist kein signiertes APK und kein Login-Beweis.
Evidence: Python 3.11 Login-Workflow-Unittests 14/14 bestanden; Review-Ledger validiert; Merge-Diff-Prüfung. Fehlgeschlagener Originallauf 40692950142 Versuch 2 bleibt erhalten. Finaler Kandidat, CI, signierte APK und Tablet-Login offen.


### 2026-10-29 — Aurion signed asset receipt and ledger provenance
Änderung: Der isolierte Signierer übernimmt den unsigned Asset-Beleg und prüft Manifest, Importzuordnung und SHA-256 der Ressourcen im signierten APK und beim Artefakt-Readback; der Review-Ledger bindet seine Reconciliation-Basis im Digest und unterscheidet diese vom geprüften Git-HEAD. Erkenntnis: Vorher ging der Asset-Beleg bei der Signierung verloren; ein Ledger kann seine eigene finale Commit-SHA nicht enthalten. Evidence: gezielte Test-Fixtures reproduzierten fehlenden Beleg und fünf Manipulationsfälle vor dem Fix; 17 Workflow-Tests und fünf Ledgerprüfungen lokal bestanden. Signierter Build, CI und Gerät bleiben offen.


### 2026-10-29 — Ledger baseline commit existence
Änderung: Ledger-Validierung verlangt ein tatsächlich vorhandenes Git-Commit für die Reconciliation-Basis; betroffene CI-Checkouts erhalten vollständige Historie. Erkenntnis: Ein neu berechneter Digest allein konnte zuvor eine erfundene 40-stellige Basis als gültig erscheinen lassen. Evidence: echte Negativprobe reproduzierte den Fehler; nach Fix vier gezielte Ledger- und 17 Login-Workflowtests bestanden. Exact-Head-CI und reale APK bleiben offen.

### 2026-10-30 — Aurion Login auf Weltstudio-Revision binden
Status: PARTIAL
Änderung: Build, Checkout, isolierter Signierer und vorhandener Pin-Regressionstest sind im Entwurf auf Aurion `36c4a98b15a431e0378b03cf825a193c3fb4cb8e` ausgerichtet. Owner-, APK-, Signatur-, Domain- und Artefaktgrenzen unverändert; bestehender einzelner Integrationseintrag fortgeschrieben.
Erkenntnis: Der frühere MCS-Quellblocker ist historisch: Aurion PR #1199 ist als `93fc8cbd7e086f6337f03b2f8929739f0773c147` gemergt und der öffentliche Exportfilter bleibt integriert. Vorhandene private Assets werden dadurch nicht zur öffentlichen APK freigegeben. Die bereits signierte ältere APK ersetzt keinen aktuellen revisionsgebundenen Build.
Evidence: Auf PR-Ausgangshead `71e58dccce365a809c5bc58e33289a1e528948c7` alle17 lokalen Python-Workflowvertragstests bestanden. Neue SHA-Erwartung reproduzierte RED gegen den alten Pin; nach Änderung aller drei Workflow-Pins wieder17/17 GREEN. Tests verwenden gekennzeichnete SDK-/HTTPS-Fixtures, keine echte APK-Signatur. Aurion-Main-CI `41127923964` publiziert echte unsignierte Login-Regressions-APK `13011079150`, keine installierbare signierte Login-APK.
Offen/Nächster Schritt: Neue Exact-Head-CI und unabhängige Review; laufenden Aurion-Produktionsrelease `41128613808/1` mit aktuellem Image-/Schema-/Runtime-Readback abschließen. Erst danach autorisierten Merge und echten Owner-Signierlauf ausführen; signiertes Artefakt herunterladen, Hash/Manifest/Signatur/DAL unabhängig prüfen. Geräte-Login bis Welcome, Tablet-Abnahme und Welt-/Receiptreadback bleiben offen.


### 2026-11-09 — G17 login signer source pin preparation
Status: PARTIAL — only an isolated Sovereign draft branch; no merge, owner signing, APK artifact, deployment or online login proven.
Task: Prepare exact-source signed Aurion Login APK after Android Preview 6dfefc6e52f73b3ba675191cc8c5e1736da896a1 showed disabled authentication; preserve separate production authority.
Decisions: Stage G17 PR #1352 revision in build/checkout/sign pin and contract test. Add pre-secret git-fetch main equality guard so a PR-only commit cannot be signed. Preserve owner-only build/sign conditions, no secrets in tests, independent package/signature/asset readback. Do not merge or dispatch until Aurion G17 PR is merged and the final main SHA is re-pinned.
Touched surfaces: .github/workflows/aurion-godot-login.yml; scripts/test_aurion_login_workflow.py; Memory.md. No Aurion gameplay/server/world mutation or production VPS action.
Evidence: https://github.com/OuroborosCollective/Echoes_of_Aurion/pull/1352 — 14/14 CI at head 6dfefc6e52f73b3ba675191cc8c5e1736da896a1, still Draft/not main; https://github.com/OuroborosCollective/Echoes_of_Aurion/actions/runs/42554639799 — unsigned/Preview APK builds but its intentional native_auth_start_enabled=false blocks login. Sovereign base main 4a55454674c4279fba0d016aa72d2a481bae4a7b. Test-first commit eb8177554ae3041f349f5170fb274464ffb2071f; source fix b09f76526cc23f2fd2953ba49887625fda1e7e1e; corrected test b04bbfe2840b5f808dff6ffbc90917176eb464fa. A failing RED execution is not independently evidenced; exact-head CI pending.
Learned: Preview export is not a signed Login export. A pinned PR SHA alone is insufficient for signing; require actual current Aurion main equality before any access to signing secrets. Restore and independently compare the original test file to avoid duplicate appended material.
Open: Aurion #1352 independent approval and merge, new main SHA re-pin and exact-head Sovereign CI; signed owner run, live assetlinks and verified APK signature/package/artifact; actual device login, zone ticket, welcome, live world/material readback.
Next safe step: Review Sovereign Draft PR and its CI; after Aurion #1352 merge replace this staging SHA with the observed Aurion merge/main SHA in the workflow and regression, rerun exact-head CI. Only then owner-authenticated signer workflow and readback; never install Preview as Login.

Follow-up in same entry (2026-11-09, pre-merge): Aurion G17 PR #1352 merged with confirmed main SHA 7ae856906107f5247e11b418c5918a0423da428d; Sovereign workflow and test pins updated to that SHA at commits 5e2918f75b0f4fa17bd188174f48b42210766d26 and 5946c14ff204a9c1781b8772ef1e82359678c3e7. The pre-merge wording above describes the earlier staging phase; final exact-head CI and signer artifact remain unverified at this checkpoint. No sign job triggered.

### 2026-11-26 — GPT-6.2 Responses routes and Android contract scan (#2462)
Status: CI-verified transport on the original PR head `fd730855681b7c660b826b8ccef7bf6967aa96e5`; isolated real-provider verification on development revision `e3ebd3bafd9049f7906f3b9c33e6e94e3c80143b`.
Change and finding: Exact Sol/Astra routes use Responses through the existing OpenRouter SDK with the existing privacy policy. The unchanged main baseline also failed the Android handoff on class-file version 69, so the contract scan selects JDK 21 for Gradle 8.11.1.
Evidence: The protected credential was used in a temporary SDK process with live catalog metadata, no application account or database writes. Each model executed one ephemeral read-only receipt tool and returned its result on the second provider call. Four independent Azure generation readbacks total USD 0.004242. Source transport SHA-256 `60a5df458d6ed9b4b675d7cd982edb3fe52177b4c238ff4e4257e06735b4ece7`; host receipts `999a8d1928c24a43a19530b2335e1258` and `3ee1a47893e64914811217fd3c8a4114`; baseline workflow [45759704841](https://github.com/OuroborosCollective/Sovereign-Studio-ato/actions/runs/45759704841).
Open: Final PR-head CI and main readback. Live route catalog lacks both entries, and product deployment, catalog refresh and application billing settlement are separate runtime work.

### 2026-11-28 — Ashen #94 broker release preparation
Change and finding: PR #2461 checks the MCP-specific FusionAuth routes and carries the four existing Ashen pins from the managed configuration into the host broker. The previous installer omitted all four pins, leaving the adapter unconfigured after installation.
Evidence: Against base `c30832586ddb61e2c47d3a077237b3af86276030`, the actual installer filter failed the new test before the fix. All 8 Ashen and 12 proxy-routing regressions passed afterward. The live broker remained on `8fe2589f73c12bc3128147d7664e8c19e26f66d8` with 0/4 Ashen tools.
Open: Verify exact-head CI, resolve the existing OAuth proxy distribution and authenticated discovery, then validate the approved immutable rollout with a rollback receipt and the live Unity Director.
### 2026-11-28 — Neuro advisory pilot and protected Owner input
Status: PARTIAL — repository implementation, API dispatch disabled pending provider-backed free-credit admission.
Change: Added the single-turn Agents SDK advisory tool, existing Owner UI target `neuro_openai_api_key` and ChatGPT-MCP fallback. Model advice carries no execution authority.
Evidence: Base `c30832586ddb61e2c47d3a077237b3af86276030`. Local RED reproduced both missing registrations. Focused MCP/installer/ledger checks passed (105), with 23 advisory checks including real SDK 0.18.2 against an upstream HTTP fixture. The private registry comparison preserved all 302 prior tool contracts and added one. Backend Owner contract checks passed (20); the disposable PostgreSQL HTTP case requires backend CI.
Learned: The dated Owner billing readback describes billing state. Safe dispatch requires fresh project/key binding and atomic grant-only reservation and settlement. Exact-head CI and immutable runtime readback are separate evidence. Owner approval precedes merge and deployment.

### 2026-11-29 — Neuro advisory billing through the OpenAI project

Status is partial pending exact-head CI, merge approval and immutable deployment. The Owner approved billable inference with the limit managed in OpenAI. The backend uses the dedicated protected credential and explicit project with an opt-in that defaults to disabled. Provider or transport failures retain the ChatGPT-MCP review path.

Local evidence includes 84 MCP tests, 36 backend tests, one PostgreSQL-dependent skip and all 303 private tool registrations preserved. The live OpenAI model metadata preflight returned HTTP 200 for GPT-5.4 mini in the selected project and 401 for an invalid project control. Terra returned 404. Model metadata establishes project and catalog access. A minimal inference canary and independent billing readback remain pending.

### 2026-12-05 — PR #2461: MCP-Metadaten auch vor der Installation prüfen
Änderung: Die Installer-Vorprüfung und die Runtime-Prüfung verwenden dieselbe Validierung der MCP-Resource, Authorization-Server-Liste und Issuer-Identität. Der fremde Root-Discovery-Pfad wird nicht mehr vorausgesetzt; fehlende oder falsch gebundene MCP-Metadaten blockieren weiterhin vor Docker- oder Dateimutationen.
Erkenntnis: Der zuvor grüne PR-Head `d08a54b23f775a5185995db69c157f893bfdbce0` korrigierte nur die spätere Runtime-Prüfung und ließ den tatsächlich vorgeschalteten Installer-Abbruch bestehen.
Evidence: Kausal rot am bisherigen Code: 5 fehlgeschlagene Unterfälle und 1 Fehler. Korrekturcommit `e552e78dbdc75aea8fa741fa47b04cd2b0cfc277`: 15 Routing- und 8 Ashen-Regressionen sowie 2 bestehende Installer-Verträge bestanden; Bash-Syntax, Diff-Prüfung und unabhängiger Review ohne Befund. Externe Testadapter sind keine Live-Evidence. Separate öffentliche GET-Readbacks lieferten am 5.12.2026 für Root-, MCP-Resource- und Issuer-Discovery jeweils HTTP 404.
Offen: CI am finalen PR-Head und Merge-Readback folgen; produktive Bereitstellung und authentifizierte Ashen-Aktivierung bleiben eigene Arbeit in ARPG-Issue #94. Dieser Arbeitsblock verändert keine produktive Installation.

### 2026-12-19 — Restore the MCP installer’s dedicated OAuth ingress check

Status: PARTIAL. The registry at the operator endpoint lacked all five owner SSH tools. At main `978f2b6c67130b1d602dabdbc98535f5234a040f` the real self-update stopped in `auth_proxy_public_routing_preflight` before MCP replacement. The old check targeted the website host after the MCP endpoint moved.
Change: Bind installer preflight and final readback to one healthy dedicated proxy, its exact HTTPS metadata and its loopback MCP handshake. Preserve the separate legacy Compose repair and all SSH authorization checks.
Evidence: The original 15 routing tests passed and the new subdomain cases failed before the patch. Afterward 22 routing tests and 15 directly invoked installer test functions passed locally, plus shell syntax, embedded JS syntax and diff checks. External adapter tests do not attest deployment. Exact-head CI, image verification, live registry and actual SSH inspection remain separate checks.

### 2026-12-19 — Keep the staged toolchain interpreter visible to systemd

The coordinated release at `c79b36a391594f3a525b84d7dbfd9deba5dc1fe5` restored the SSH registry and a direct owner SSH shell succeeded. Both toolchain units required rollback during that release because uv selected a home-managed interpreter hidden by ProtectHome. The installer now selects an installed system Python and validates its resolved path before activation, retaining service isolation. The protected host probe reproduced exit 203 and both profiles ran Python 3.11.18. The offline locked dry run selected that interpreter. All 19 baseline deploy tests passed, both new cases failed before the patch and all 21 passed afterward. CI and the next signed deployment readback remain separate.

## 2026-12-30 · Sovott SOFA guidance

Appended the Sovott-only authorization to AGENTS.md. At 10e0eca54481 the GitHub readback matched the reviewed text and retained the previous rules byte for byte. Verified anonymized findings are eligible under the account policy. Host details and core secrets stay private. Check CI and owner merge approval separately. No deployment or SOFA post.
