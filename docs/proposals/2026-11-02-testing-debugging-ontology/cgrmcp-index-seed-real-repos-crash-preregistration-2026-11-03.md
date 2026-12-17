---
title: cgrmcp index-seed real-repository and crash/concurrency qualification
date: 2026-11-03
status: prospective hypotheses, before new CI execution
project: rock-solid-sites/ases-plugins
method: ASES proposed testing-and-assurance + debugging ontology, local application
authority: research only; draft branches remain nonproduction
---

# Index seeding: real-repository and crash/concurrency qualification — preregistration

**Historical preregistration:** These were prospective hypotheses frozen before the described CI execution. Results are summarized in the [real-source observation record](cgrmcp-real-source-crash-results-2026-11-03.md). The original synthetic rationale and controls are in [seed preregistration](cgrmcp-index-seed-hypotheses-2026-11-03.md) and [observations](cgrmcp-index-seed-results-2026-11-03.md). Draft PR #24 was working code, not production acceptance.

## Reason for experiment

Prior CodeGraph 1.6.0 synthetic TypeScript and Go trials suggested that a staged index could be backed up from a ready immutable commit and synchronized without editing source. Savings varied roughly 14–46% in single-run worker measurements, while whole-task latency was inconsistent. The proposed experiment asked whether this generalized to real public source trees and adjacent developer commits, whether failed or killed staging left recoverable state, and whether online backup stayed consistent alongside WAL readers and writers. It did not authorize production routing changes.

## Frozen test cases and competing hypotheses

| ID | Hypothesis and measurement | Falsification or uncertainty |
| --- | --- | --- |
| R1 | TypeScript `unjs/ofetch`: pinned parent/child, indexed files/nodes/edges, sampled symbols, complete callers, and source facts | Missing or stale graph result; count equality alone insufficient |
| R2 | Rust `sharkdp/fd` and Go `junegunn/fzf` test language coverage with the same oracle | Shared Rust module-scope limitation or other parser issue must be classified, not silently accepted |
| R3 | Alternated repeated trials measure prep, backup, indexing, readiness time, database growth, and ranges/medians | Backup overhead may erase savings; CI variance may leave result inconclusive |
| R4 | Cross-process WAL writer/readers during backup; checksum, `quick_check`, and row-set invariants before/after | Source mutation, corruption, lost rows, or lock contention |
| R5 | SIGKILL a disposable in-progress stage; verify interrupted status, cleanup, retained ready snapshot, retry, and second-boot no-op | Partial stage becomes ready, source changes, or reconciliation fails |
| R6 | Canonical URL, commit format, executable and extraction identity gate reuse | Reuse despite wrong identity, corrupt metadata, or no clean fallback classification |

## Real repository fixtures (read-only public sources)

The preregistration pinned immutable public Git revisions, cloned into disposable CI temporary folders with hooks disabled. Repository files were not to be executed and dependencies were not to be installed; indexing operated on source text. Unexpected tree size or network failure would fail closed rather than silently select another revision.

| Language | Repository | Parent | Child and changed files |
| --- | --- | --- | --- |
| Rust | `sharkdp/fd` | `d96ed27204480561d07fe78de416bebc7b382845` | `4f757533d0b5861a82c24024e4efb450cc6fb5f7`, `src/filesystem.rs` |
| Go | `junegunn/fzf` | `26ff936df038b6a62ec42cf18db27b2ea2bb8ec3` | `99bfd5aa0f66133d7dcfbf18f8044eb765f04649`, `src/actiontype_string.go`, `src/options.go`, `src/terminal.go` plus docs/tests |
| TypeScript | `unjs/ofetch` | `6a879d46bdf9f9d4e65b975b91ba3e005e132771` | `5f17585adc357ba4626874d69e377d970ae4b276`, `src/fetch.ts` plus tests/package metadata |

The fixtures were three public projects, not private production repositories. The plan required source-tree SHA-256, actual index/version sizes, disabled hooks, and no repository script execution. A project that exceeded time limits would be scoped as blocked rather than substituted.

## Tests and acceptance boundaries

The plan fixed CodeGraph 1.6.0 and Node 22, explicit query limits to avoid the documented 20-caller truncation, and comparison of independent cold index, seed-copy-plus-sync, direct expected source facts, and file lists. Errors, confirmed missing symbols, and unavailable network/runtime were to be classified separately as ERROR, FAIL, or BLOCKED. Multiple trials would alternate order; correctness was separate from timing, and no CPU/RSS or provider-cost claim was allowed without measurement.

Crash and WAL tests were to use isolated synthetic stores with positive and negative controls: a valid ready snapshot, interrupted attempt, clean retry, and second-boot no-op. CodeGraph status alone was not an independent completeness proof; source facts, direct graph queries, and cold-index parity were separate evidence levels.

## Stop and next decision

Promotion would stop for a substantive graph mismatch, mutation of the original source database, partial-ready artifact, failed cleanup, or unexpected binary execution. An upstream 1.6.0 defect would be preserved and classified; any newer release would be a separate versioned experiment. Only if controls passed would a changed-file-ratio and backup-overhead reuse cost predictor be considered, still opt-in pending task-value, resource, and recovery evidence.

The plan called for preserving fixtures, trial metadata, CI links, and failure classifications. GitHub Actions logs were not considered a durable independent archive; status remained `ARCHIVE_NOT_VERIFIED` until evidence was downloaded, hashed, uploaded, and read back. No external archive, production action, or Backblaze B2 operation was authorized.
