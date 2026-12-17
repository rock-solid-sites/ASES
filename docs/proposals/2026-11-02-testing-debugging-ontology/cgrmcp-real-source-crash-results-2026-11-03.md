---
date: 2026-11-03
document_type: ASES experimental observation and decision record
status: partial qualification; Go failure remains unresolved
authority: research only, not production release or Processor policy
preregistration: cgrmcp-index-seed-real-repos-crash-preregistration-2026-11-03.md
---

# Real-source CodeGraph index-seed qualification — observed results

**Historical research record.** This document reports bounded experiments, not production release authority. See the [prospective preregistration](cgrmcp-index-seed-real-repos-crash-preregistration-2026-11-03.md) and [historical crosswalk](cgrmcp-engine-scope-migration-results-2026-11-03.md#local-reconciliation-historical-indexing-identity-and-continuity-research-2026-11-26). The original 1.6.0 Go failure remains part of the evidence even though later, version-isolated 1.6.2 trials did not reproduce it.

## Scope and evidence

CI run [41701139522](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41701139522) tested pinned CodeGraph 1.6.0 on Ubuntu using real adjacent public Git parent/child revisions for Rust `sharkdp/fd`, TypeScript `unjs/ofetch`, and Go `junegunn/fzf`. Each seeded child index was compared with a clean index of identical child source. Trials alternated order and recorded durations, indexed files, node/edge/kind counts, sampled symbols and callers, and source-file SHA-256. The initial parent database was checked for modification. This measured index correctness and worker costs, not MCP launch performance or agent benefit.

The workflow **failed** on the Go graph disagreement. It must not be reported as a green suite or averaged away.

## Real-source observations

| Case | Child revision | Parity | Seeded median | Clean median |
| --- | --- | --- | ---: | ---: |
| Rust `sharkdp/fd`, `src/filesystem.rs` | `4f757533d0b5861a82c24024e4efb450cc6fb5f7` | Pass 3/3 | 421 ms | 662 ms |
| TypeScript `unjs/ofetch`, `src/fetch.ts` | `5f17585adc357ba4626874d69e377d970ae4b276` | Pass 3/3 | 652 ms | 865 ms |
| Go `junegunn/fzf`, several `src/*.go` files | `99bfd5aa0f66133d7dcfbf18f8044eb765f04649` | Fail first trial | Not qualified | Not qualified |

Rust timings were 539/662, 413/663, and 421/631 ms (seeded/clean); its child databases were about 2.1 MiB. TypeScript timings were 652/864, 660/880, and 644/865 ms; seeded databases were 508 KiB versus 492 KiB clean. These small samples support only fixture-specific elapsed-time observations, not a general speedup claim.

The first Go comparison had 116 files and 2,925 nodes on both paths, with matching kinds and extraction version 25, but the seeded graph had 13,091 edges versus 13,105 clean. These are graph relationship counts, not a truncated caller query. The [diagnostic run 41701972587](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41701972587) compared canonical SQLite edge multisets: two independent cold builds each had 13,105 edges, while the seed lacked 14 `contains` edges connecting Go types/aliases to methods. Missing examples included methods on `resumableState`, `actionType`, `Terminal`, `byTimeOrder`, `Options`, and `placeholderFlags`, from `src/terminal.go`, `src/actiontype_string.go`, `src/options*.go`, and `src/terminal_test.go`. The evidence supports incremental-specific loss for this 1.6.0 fixture; cold-build nondeterminism and query truncation were weakened or rejected as explanations. The extractor/linker mechanism remains unresolved.

## Concurrency and crash controls

The independent crash/concurrency job in run 41701139522 passed. During a one-shot WAL overlap, a writer produced 200 rows while backup ran after row 20 and a read-only connection was active. The backup contained a consistent 27-row prefix, passed SQLite `quick_check`, and the writer completed. This was not a sustained contention or starvation test.

A worker fixture wrote a partial staging database, `indexing` manifest, and stale lock, then received SIGKILL. Boot reconciliation marked the attempt `failed(index_interrupted)`, preserved its attempt count, cleared the staging file and lock, and left the previous ready database selectable; a second boot did nothing. This did not kill native SQLite `backup()` at every possible instruction boundary. Successful real-source CI artifacts were retained for 30 days only; independent archive status was `ARCHIVE_NOT_VERIFIED`.

## Architectural decision (provisional)

Do not merge, deploy, or globally enable index reuse based on these results. The 1.6.0 Go mismatch blocks correctness qualification. Passing backup and cleanup controls do not establish active-engine resolution correctness. A healthy status flag is not a graph-equivalence proof; a reusable-result contract may need source revalidation or an independent graph fingerprint/oracle. The initial next step was a second clean graph and canonical edge comparison, followed by a separately versioned upstream control if the mismatch persisted.

## Later diagnostic addendum — exact Go relationship-loss evidence

The canonical multiset comparison in run 41701972587 found 14 missing and zero extra edges in the seeded 1.6.0 graph relative to both cold builds. File, node, kind, and extraction-version counts agreed. The classification was G1 incremental-specific edge loss **SUPPORTED**, G2 cold-build nondeterminism **WEAKENED**, G3 query truncation/instrument defect **REJECTED** for this observation, and G4 precise causal mechanism **UNRESOLVED**. Thus `status --json` alone is not sufficient evidence of graph equivalence.

## Later upstream-version control — CodeGraph 1.6.2 (separately qualified)

Version-isolated run [41702509899](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41702509899) installed `@colbymchenry/codegraph@1.6.2` independently; the cgrmcp 1.6.0 runtime package and lockfile stayed unchanged. On the same pinned Go source, seeded and two cold builds had identical complete edge multisets: 116 files, 2,925 nodes, 13,024 edges, extraction version 27. The first timing sample was 2.46 s seeded versus 4.43 s clean. Different absolute counts across engine versions are not a parity comparison. This bounded control shows the 1.6.0 symptom did not reproduce for these inputs under 1.6.2; it neither identifies the fixing upstream change nor establishes general correctness. The upstream release recommends reindexing after extraction semantics changed. Never relabel or serve a 1.6.0 database as 1.6.2.

## 1.6.2 repeated-trial qualification — later addendum

Run [41702907364](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41702907364) repeated the Go comparison. The initial three-way comparison again had identical 13,024-edge multisets, 116 files, and 2,925 nodes at extraction version 27. Three alternating parity trials passed; seeded/clean times were 2.64/3.14 s, 2.26/3.12 s, and 2.28/3.11 s, for medians of 2.28 and 3.12 s (about 27% less measured elapsed time). Seeded storage was about 12.24 MiB versus 11.86 MiB clean. These three samples on one runner do not establish resource, billing, or user-task savings.

The current cgrmcp development runtime remained pinned to 1.6.0. Any development upgrade would need a clean rebuild of old indexes and fresh acceptance gates; the old negative result must remain visible until a version guard or explicit fix is installed.

## Migration blocker discovered in source review — version-agnostic snapshot identity

Source review found that `SnapshotManager.open` and `resolveSnapshot` use repository/commit readiness without checking the current CodeGraph version. Public `snapshot_id` also omits producer/version/extraction identity. A package bump alone could therefore serve a 1.6.0-built ready snapshot under 1.6.2. The seed-selection version gate does not protect lookup of already-ready snapshots.

Do not upgrade an existing store in place. The proposed safety boundary was a new version-scoped store root or explicit versioned IDs/registry migration, a `repo_explore` compatibility gate that still permits safe raw source reads, and clean reindexing. Keep old evidence until replacement and rollback are verified. This is a design blocker, not an implemented migration or global Processor policy.

## Later 1.6.2 cross-language replication

Cross-language run [41703432405](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41703432405) tested the same immutable Rust and TypeScript revisions with isolated CodeGraph 1.6.2, extraction version 27. Both passed 3/3 parity trials. Rust seeded/fresh medians were 742/1,228 ms (~40% lower), with databases about 2.11/2.12 MiB. TypeScript medians were 834/1,026 ms (~19% lower), with databases about 588/560 KiB. Together with the Go 1.6.2 triplicate, these are three samples per source, not engine guarantees or agent-level cost results.

These later 1.6.2 observations do not erase the 1.6.0 failure, prove all graph content correct where both paths share an extractor error, or justify serving 1.6.0 indexes under 1.6.2. No production deployment, merge, or default-on setting was authorized by this research.

## Additional historical controls and proposed implications

Eight existing seed regression unit controls also passed; further service tests are recorded in the [seed results](cgrmcp-index-seed-results-2026-11-03.md).

The proposed next acceptance gates were versioned cgrmcp MCP end-to-end across Rust, Go and TypeScript; migration/reindex behavior on startup or explicit operator action; mixed-version manifest/index registry checks; multiple commits/branches; repeated WAL contention and crash boundaries; representative large repositories; performance/resource accounting; and independent evidence archiving. These were historical proposed gates, not authorization to reopen the retired service.

Proposed ASES Processor generalization: a derived result's address must not falsely imply cross-producer reuse. Commit-only snapshot IDs demonstrate the distinction between work identity and result identity; validity must also bind to the actual producing engine/version/schema. This was a proposed generalization, not an adopted universal kernel rule.
