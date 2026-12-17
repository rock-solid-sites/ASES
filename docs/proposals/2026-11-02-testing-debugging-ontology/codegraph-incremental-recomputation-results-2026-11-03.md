---
title: CodeGraph Incremental Recomputation — Observations and Decision Record
program: ASES / EDASES
document_type: Research Experiment Result
status: Experimental evidence; production acceptance not granted
authority: Research; not canonical policy
date: 2026-11-03
preregistration: docs/proposals/2026-11-02-testing-debugging-ontology/codegraph-incremental-recomputation-preregistration-2026-11-03.md
project_repository: rock-solid-sites/ases-plugins
project_branch: experiment/cgrmcp-incremental-recompute-2026-11-03
---

# CodeGraph incremental recomputation — observed results

**Historical disposition:** These observations concern a synthetic fixture and do not authorize a production migration. The [preregistration](codegraph-incremental-recomputation-preregistration-2026-11-03.md) was committed to ASES main at `f6e5c528fa01ee18a71d0caf98e162a1f5ebdf87` before execution. Later seeded-service and real-source results qualified these findings; see the [historical crosswalk](cgrmcp-engine-scope-migration-results-2026-11-03.md#local-reconciliation-historical-indexing-identity-and-continuity-research-2026-11-26).

The experiment used pinned CodeGraph CLI 1.6.0 on GitHub Actions Ubuntu / Node 22 with a synthetic, commit-controlled 160-module TypeScript repository (about 1,280 generated callable functions plus a small core and consumer). All workspaces and databases were temporary. No live VPS or Backblaze B2 operations occurred. The pinned dependency did not prove the VPS service's running version. Draft project work was tracked in [PR #23](https://github.com/rock-solid-sites/ases-plugins/pull/23), stacked on #22.

## 1. Source-backed reasons and pretest expectations

The prior two-commit storage sample had about 5.1 MiB of CodeGraph index in 6.6 MiB of published snapshots. Deduplication and compression reduced retained data but did not avoid repeated computation. The frozen experiment tested native `sync` before changing cgrmcp's materialization or ready-snapshot contract.

## 2. Execution chronology — failures are not erased

| Run | Observation | Classification |
| --- | --- | --- |
| [41668599872](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41668599872) | `--version` confirmed 1.6.0; no-op sync reported up-to-date, and an edited function was removed/reindexed. | PASS for instrument discovery, not full parity |
| [41669110359](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41669110359) | Seven cases; only no-change and documentation-only comparisons passed. Caller lists differed on source-changing cases. | FAIL for initial parity instrument |
| [41669548094](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41669548094) | File/node/edge counts and checked symbols agreed; only 20-entry `coreBase` caller lists differed. | Instrument limitation isolated; no proven index defect |
| [41670081543](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41670081543) | Caller/callee limits raised to 5000 and query symbol limit made explicit; 7/7 parity and source-oracle cases passed. | PASS for corrected full CLI oracle |
| [41670688612](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41670688612) | Repeated 7/7 pass; a quiescent index copied to another checkout, synced after edits/deletion, and matched clean rebuild. Original source and DB SHA-256 remained unchanged. | PASS for isolated cross-checkout comparison |

The early apparent failure was caused by CodeGraph issue [#1639](https://github.com/colbymchenry/codegraph/issues/1639): CLI defaults silently limited callers/callees to 20 and query output to 10, without a truncation signal. Changed row ordering produced different truncated subsets from otherwise complete graphs. Those failed CI runs remain evidence of an oracle error, not established stale edges. Separate upstream stale-edge issues [#773](https://github.com/colbymchenry/codegraph/issues/773) and [#1240](https://github.com/colbymchenry/codegraph/issues/1240) were contextual threats, not diagnoses of this test.

## 3. Hypotheses adjudicated, within tested scope

| Hypothesis | Observation and conclusion |
| --- | --- |
| H1, changed-source sync parity | Fresh and warm paths agreed across 7/7 controlled source states; changed functions were removed/added correctly. Supported within tested source facts and query surfaces. |
| H2, incomplete/no-op sync | Rename, deletion, new-symbol, and import-change controls passed. Weakened, not globally eliminated. |
| H3, changed-file cost | Successful-run medians were 0.53 s sync / 0.82 s clean, then 0.64 s / 1.02 s. Preliminary 36–37% lower elapsed time on this corpus, not a universal benchmark. |
| H4, no-change work | Sync reported already up-to-date; one run was about 0.28 s versus 0.80 s clean. Partial support; physical I/O and writes were not measured. |
| H5, structural correctness | Add, rename, delete, file-delete and exported-symbol/import cases matched complete cold-query sets and selected direct source facts. Supported only within those cases. |
| H6, cross-checkout reuse | One isolated synthetic comparison matched fresh status, exact-symbol/caller observations and graph counts after copying a quiescent index; original source and DB stayed unchanged. |

The oracle was not fully independent because both paths used the same CodeGraph engine. Direct source assertions qualified selected facts, not all parser or AST behavior. CLI queries also did not establish live MCP or ChatGPT-client behavior.

## 4. Storage and timing evidence, readable units

The 160-module fixture's index was about 2.5–2.6 MiB. Timings included Node/CLI startup and runner caching; they are wall-clock command measurements, not isolated CPU savings.

In run 41670688612, copying an approximately 2.5 MiB quiescent index to a temporary checkout took 0.003 s; sync took 0.69 s versus 1.01 s for fresh init. This single comparison was about 31% lower wall time for copy plus update. Sync reported two changed files, one modified and one removed. This did not measure a deployed cache manager, peak disk/RSS, or larger repositories.

## 5. Interpretation versus decision

The supported research decision was to investigate a disabled-by-default cgrmcp index-seeding candidate on a new staging tree. The proposal required matching repository identity, CodeGraph version, extraction/schema/config; copying rather than hardlinking a quiescent database and required metadata; syncing and validating the new stage; and falling back to clean `init` for missing, stale, corrupt, partial-WAL, or incompatible seeds. A published ready snapshot was never to be mutated.

These findings did not authorize release or merge, implicit reuse without sync, live SQL/WAL backup correctness, concurrent writer safety, crash/restart copying, invalidation across parser/schema/config changes, Rust/Go or large real-repository parity, CPU/RSS/peak disk or remote-cost savings, or a shared Processor API. CodeGraph 1.6.2 was published but was not the tested engine. The next proposed discriminator was seed-failure/invalidation testing with intact prior snapshots and clean-build fallback, followed by representative Rust, Go, and TypeScript repositories.

The linked CI logs and commits had no independently captured and read-back archive: `ARCHIVE_NOT_VERIFIED`. Independent raw artifact retention remained open; this result was not operator acceptance of production changes.

## Retained research qualifications

Subsequent seeded-service and real-source tests exposed a genuine CodeGraph 1.6.0 Go discrepancy, distinct from the original CLI-truncation false failure. See the [historical crosswalk](cgrmcp-engine-scope-migration-results-2026-11-03.md#local-reconciliation-historical-indexing-identity-and-continuity-research-2026-11-26). In the seven-case fixture, sync reported only changed source files rather than scanning all source for a full rebuild; this observation is not an independent physical I/O or CPU measurement.

Before copying the SQLite database and required metadata, the proposed seed investigation must acquire or validate safe read-only/quiescent access to the source index. Record seed provenance and fallback reason for later Processor/reuse research.
