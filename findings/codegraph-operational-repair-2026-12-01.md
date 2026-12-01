# CodeGraph operational repair — recovery and A/B evidence, 2026-12-01

Status: diagnosis and implementation input; NOT production acceptance. Work Notes WNASES-52. Peritus research remains suspended. No changes to the donor, storage, credentials, or operational runner in this checkpoint.

## Recovered authority and actual surfaces

WNASES-28/29, ASES-17 and PRs #110/#116 establish direct GitHub issue → Actions → B2 → issue comment, explicit public ref selection, exact commit and producer-version cache identity. WNASES-30/31 retain read-only inventory and separately authorized exact deletion. ASES-24 backlog status conflicts with its own implemented/verified body; no status mutation here. The Nov 26 operational review explicitly deferred extra operations while recording omitted Voyager files; that historical disposition is superseded for WNASES-52 by the owner instruction to expose appropriate native operations and use current upstream with minimal adaptations. The November 29 VPS WU-10 canary is NOT a research gateway.

Direct file reads at checkpoint:
- `.github/scripts/codegraph-public-explore.sh` blob bc7d386d0f6403a313e503f6a435105bf0695cae: pin 1.6.2, installs CLI, exact runtime check, only explore, truncates answer with head -c 40000.
- `.github/workflows/codegraph-public-explore.yml` blob d5a3b2e5d70ee3ce3f8e27766be3f99a44d2ae30: independent 1.6.2 branch-test install; main-only issue/dispatch route, authorized issue author, B2 environment; JS character truncation after shell byte truncation.
- `.github/scripts/test-codegraph-b2-cache.sh` blob 26957b01e773feb0261a413d05fe71de620d5a80: third independent 1.6.2 fallback; reuse fixture/ref/corruption gates. Existing tests check some source strings, not full structural semantics.
- `skills/current/codegraph-actions-repository-research/SKILL.md` blob ae08e397db537aad39febb005132d8e8a3ec7058: v1.2.2, describes 1.6.2 and explore-only issue body.
- Private vps-bootstrap main codegraph/payload.sh blob 4a36e3a7c691dff1f0c769fcf253f03f1b81cbe4 and README blob 10625039af0b42054ffba1e2afc551ae355c8bff: 1.6.6, registry integrity/tarball hash/runtime verification, signature audit recorded (failure is reported, not gated), bounded diskless small repo. Independent deployment scope, not a production route. Reuse its verification approach, do not expose private material.
- Upstream [v1.6.7](https://github.com/colbymchenry/codegraph/releases/tag/v1.6.7), released 2026-11-30, confirmed latest on 2026-12-01. Candidate only.
- [Historical crosswalk](https://github.com/rock-solid-sites/ASES/commit/e7091aec6bce79f4ff83815d34f4cc26feb1569a) links six unmerged experimental PRs in ases-plugins (#23/24/28/29/30/31 at Nov 26 check): reuse lessons on version identity, exact executable match, explicit CLI limits and independent oracle; incremental seed/old endpoint migration/backup research not required for this repair. Do not revive retired MCP, whose four-operation surface was repo_open/repo_explore/repo_status/repo_read.

Observed failure mechanism: independently maintained deployment/test/doc version literals and no shared release adoption gate; previous closure tested transport/cache/ref integrity without a retrieval coverage gate. Earlier experimental branches and newer VPS canary did not update Actions. This explains divergence; no evidence of a specific failed deployment attempt or actor-level cause.

## Existing experiment evidence

[Run 46557278912](https://github.com/rock-solid-sites/ASES/actions/runs/46557278912), experiment head 132c25579a3d1f732712e1519c9d09d3a5681f8e. Both ZIPs downloaded through GitHub connector and inspected locally:
- 1.6.2 artifact 15442879894, SHA-256 e4d539e449ae09f7860853e8690625ad4578a016e372592c4e4554ea870e28b2.
- 1.6.7 artifact 15443468916, SHA-256 e6cc9c43e1165b485244e8f7aace55ac2e8ea674d628be178a907f8d41259572.
- Artifacts expire 2026-12-15; these are GitHub-reported archive digests. No permanent raw archive publication claimed.
- Source SHA 9af00845b71a4ee793ecc2f9b5d05adb749a009d, public Corvidae-Coding-Projects/Project-Peritus. Five actual struct definitions confirmed with exact GitHub reads: ProductRunService crates/app/peritus-daemon/src/product_run.rs:58; ProductRunner crates/app/peritus-product-runner/src/execution/types.rs:21; DeveloperLoop crates/orchestration/peritus-agent/src/developer/entry.rs:12; AgentDriver crates/orchestration/peritus-agent/src/runtime/driver.rs:235; OrchestratorDriver crates/orchestration/peritus-orchestrator/src/runtime/driver.rs:37.

| Probe | 1.6.2 | 1.6.7 |
| --- | --- | --- |
| Broad explore: actual requested definition lines present | 0/5 | 0/5 |
| Multi-symbol explore: actual requested definition lines present | 2/5 | 5/5 |
| Names-only explore: actual requested definition lines present | 3/5 | 5/5 |
| Query: exact expected struct first result | 5/5 | 5/5 |
| Node: exact expected struct location present | 5/5 | 5/5 |
| Negative query | [] | [] |
| ProductRunService callers total (returned) | 33 (20; truncated) | 89 (20; truncated) |
| ProductRunner callers total | 1 | 18 |
| DeveloperLoop callers total | 1 | 4 |
| AgentDriver callers total, mixed definitions | 5 | 8 |
| OrchestratorDriver callers total | 1 | 1 |
| All five struct-level callees totals | 0 | 0 |

Definition-line coverage measured by exact pub struct names in returned source; does not imply complete file/method/path coverage. Both versions' AgentDriver node shows a second discovery enum member at discovery/proptest-praxis/src/main.rs:42. The new callers result's only calls-type AgentDriver entry is an incidental discovery function (explicit, line 374), not production driver execution proof. Struct-level ProductRunner new callers are imports/references, not actual method call edges. Direct source [launch.rs](https://github.com/Corvidae-Coding-Projects/Project-Peritus/blob/9af00845b71a4ee793ecc2f9b5d05adb749a009d/crates/app/peritus-daemon/src/product_run/execution/launch.rs#L102-L126) establishes ProductRunner::converse_folder, ::converse, ::run_folder, ::run calls; old caller result does not even include that file, new includes its import. Direct [local_context/driver.rs](https://github.com/Corvidae-Coding-Projects/Project-Peritus/blob/9af00845b71a4ee793ecc2f9b5d05adb749a009d/crates/app/peritus-product-runner/src/local_context/driver.rs#L50-L85) establishes DeveloperLoop::run_interactive_for_role, ::run_with_context and ::run invocations; old struct caller result only includes mod.rs import, new adds driver.rs import. These provide independent method-level positive controls for next qualification; actual method-level CLI results not yet run. Neither graph absence nor broad explore output proves disconnected code.

The two omitted files in 1.6.7 are release/templates/release-inputs.template.json and release/templates/acceptance-evidence-map.template.json, both classified Liquid with one node each by 1.6.2. No added file. New Rust file count 3761, 3606 parsed with symbols; reported parse errors, unparsed languages, reindex pending, oversize files all zero. Extraction versions 27 vs 30. Index complete and quick_check passed for both. All commands recorded exit 0; query default limit 10 warning on stderr (except OrchestratorDriver, 7 hits); caller default 20. Do not confuse a clean job with assertion success. No comprehensive edge-accuracy comparison or fresh/restore parity yet.

## Implementation input (candidate contract, not deployed)

Keep the existing issue title and plain question backward compatible. Add an explicit versioned structured request body (operation plus validated parameters), and equivalent manual dispatch. Use a strict operation/argument whitelist and argv arrays; reject unknown/duplicate keys, type errors, arbitrary flags, traversal, source/project overrides and untrusted shell execution before clone/cache. No credentials in logs; preserve owner/main-only/public target and B2 integrity checks. Do not pass target-controlled execution arguments to shell evaluation.

[Exact tagged CLI reference](https://github.com/colbymchenry/codegraph/blob/v1.6.7/site/src/content/docs/reference/cli.md) documents explore, query, node, callers, callees, impact, implementations, context, files, affected, cycles, status. Qualify all read-only appropriate operations against installed per-command help and real output; no invented trace command. File/qualified symbol selectors, limits, depth, JSON, filters and paging only as supported; affected takes bounded repo-relative changed paths; cycles exit 1 means detected cycles if well-formed result, not automatically infrastructure failure. Do not expose init/index/sync/uninit/upgrade/install/uninstall/daemon/serve/unlock/telemetry/UI as agent research operations. Internal indexing remains controlled.

Proposed version authority: one machine-readable approved release manifest in ASES main with exact npm package/version, verified package/actual platform distribution integrity and expected extraction identity. Runner and test installer derive from it; skill points to it rather than independently hardcoding release. VPS canary uses same release record (pinned reviewed reference or synchronized copy with parity check) without implying production VPS route. Keep candidate/approved distinction. Check upstream latest on a lightweight scheduled check and at qualification start; surface drift, don't auto-adopt. Adoption updates manifest and dependent surfaces as one qualification/publication work unit; require mechanical consistency checks, no silent stale literal. Exact candidate 1.6.7 still needs install provenance/compatibility and gate tests. Preserve old cache objects and producer separation; no cache deletion authorized here.

Result contract: retain full stdout/stderr and machine-readable provenance/status under a run artifact; connector download was proven for these two ZIPs. Issue comment is a bounded UTF-8-safe preview with explicit upstream and transport truncation indicators, full artifact identity/link, query status (including empty, ambiguous, truncated), source SHA, engine/extraction identity and index state. Never cut JSON in-place or imply omitted source is read. For large structured results provide validated selectors/limits and pagination/chunking as supported, otherwise full artifact. Distinguish actual call vs import/reference/instantiation.

Next candidate gates: installed help inventory + version/integrity checks; fixture exact definitions/qualified names/ambiguous names/source lines/directed method edges including negative controls; existing B2/ref/authorization test preservation; old plain body and structured requests for every supported op; large/UTF-8/JSON/empty/stderr/limit/cycles semantics; pinned Peritus method-level controls above and broad coverage limits; fresh/restored same version/source parity with timestamp-like fields normalized only if explicitly justified; branch credential-free, then authorized main end-to-end before declaring readiness. Publish updated runtime/skill/tests/version policy and reconcile VPS scope; no upstream changes, no new Peritus research, no MCP revival. Preserve evidence before disposable branch cleanup.
