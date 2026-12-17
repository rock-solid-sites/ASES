---
title: cgrmcp Indexed-Snapshot Reuse — Development Hypotheses (2026-11-03)
program: ASES / EDASES
document_type: Pre-execution experiment addendum
status: Research; opt-in local trial; NOT production acceptance
prerequisite: codegraph-incremental-recomputation-results-2026-11-03.md
date: 2026-11-03
---

# Indexed-snapshot seed and failure recovery — frozen expectations

**Historical status:** This was a pre-execution addendum for an opt-in local trial, not production acceptance or an active deployment plan. It followed the [incremental recomputation results](codegraph-incremental-recomputation-results-2026-11-03.md); the later [seed results](cgrmcp-index-seed-results-2026-11-03.md) and [historical crosswalk](cgrmcp-engine-scope-migration-results-2026-11-03.md) qualify synthetic and real-source evidence.

The preceding synthetic CodeGraph 1.6.0 experiment found warm/cold graph parity over seven source-change states and one successful cross-checkout reuse. Existing cgrmcp behavior still built a fresh index for every immutable commit. This experiment's objective was to determine whether a bounded, reversible seed optimization merited further study, not to merge it or declare production readiness.

## Why test this?

Index reuse might avoid parsing, but unsafe copying could corrupt cross-commit answers, mutate published evidence, or copy a SQLite database while a WAL writer was active. The earlier approximately 2.5 MiB offline copy did not cover concurrency, provenance, invalid versions, crashes, or fallback. SQLite online backup was proposed for WAL-bearing sources, subject to qualification; no general efficiency gain was assumed from one timing.

## Competing hypotheses and pre-run discriminators

The frozen threats were: S1, a matching healthy same-repository seed can sync to correct results while the old snapshot hash remains unchanged; S2, wrong-repository, failed-manifest, same-commit, incompatible-version, or corrupt seeds are rejected with a logged reason and clean init; S3, WAL and concurrent readers require a consistent online backup; S4, partial-copy/runtime failures must remove the partial seed and recover through clean init; S5, fast status must be checked against fresh-index and direct source-fact oracles with complete caller sets; S6, benefits must include backup, sync, clean-reference, storage, and secondary costs; S7, engine/extraction changes must fail closed to a clean build.

## Selected method, costs and stop conditions

The selected method proposed isolated GitHub Actions stores and disabled-by-default `CGRMCP_REUSE_INDEX=1`, seeding only a new mutable stage and keeping published snapshots immutable. It preferred `node:sqlite` online backup over filesystem copying of a live DB, contingent on Node 22.16+ support; absent that capability, no reuse was to occur. Candidate size/work was to be bounded, databases never hardlinked, and WAL/SHM/locks excluded from the stage. Backups were to pass SQLite integrity checks before sync.

A clean status alone was not a correctness oracle. Fresh rebuild and direct source facts were required, with explicit non-truncating query limits because prior CodeGraph 1.6.0 output silently truncated caller lists. PASS, FAIL, BLOCKED, and NOT_RUN were to remain distinct. The proposed test excluded VPS access, Backblaze, archive deletion, and broad repository scans.

Further experiments required both seed and clean paths to pass, invalid seeds not to become ready, original snapshots to remain byte-unchanged, and retained failure records for fallback. Any graph discrepancy, source mutation, unbounded backup, or destructive fallback blocked promotion. CI links alone did not establish durable evidence; `ARCHIVE_NOT_VERIFIED` was to persist until independent read-back. Methods were selectively applied research proposals, not ASES-wide governance. This path remains historical and grants no deployment authority.

## Retained research qualifications

The S3 control requires SQLite online backup from a read-only connection using a WAL-bearing source and a separate active reader, a consistent copied DB and byte-exact preservation of the original state; use clean initialization when online backup is unavailable. S6 requires measurement of seed time, incremental time, clean-reference time, index block footprint and secondary overhead, with no blanket speedup claim without repetitions. The earlier CodeGraph 1.6.0 caller-output incident was silent truncation to 20 items: request complete result limits.

The prior approximately 2.5 MiB offline index copy matched a clean rebuild; it did not qualify live concurrency, provenance, invalid seed versions, crashes or fallback. The S5 oracle compares added, renamed, deleted and export changes against both an independent fresh index and direct source facts, including full caller sets with explicit non-truncating limits. A wrong-version or corrupt seed must fall back cleanly. A broken incremental result must never publish without a recognized complete state.
