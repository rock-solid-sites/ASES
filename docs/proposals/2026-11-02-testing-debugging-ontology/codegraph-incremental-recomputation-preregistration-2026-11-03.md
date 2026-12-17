---
title: CodeGraph Incremental Recalculation — Pre-observation Experiment Record
program: ASES / EDASES
document_type: Research Experiment Preregistration
status: Experimental / hypotheses frozen before execution
authority: Research; not canonical policy
date: 2026-11-03
project_repository: rock-solid-sites/ases-plugins
project_branch: experiment/cgrmcp-incremental-recompute-2026-11-03
method_source: proposal/testing-and-assurance-method-2026-11-01
---

# CodeGraph incremental recomputation — experiment preregistration

**Historical scope:** This is the prospective record written before incremental-update tests. It froze hypotheses and test selection; it did not adopt draft ASES testing proposals as global rules or authorize a production change. The later [observed results](codegraph-incremental-recomputation-results-2026-11-03.md) preserve both the initial test-oracle failure and the qualified outcomes.

## 1. Why conduct this experiment?

The cgrmcp connector created a fresh checkout and ran CodeGraph `init` for each distinct commit. Earlier two-commit synthetic measurements found about 8.2 MiB of store footprint, including about 5.1 MiB of CodeGraph index files before source hardlinking. Deduplication and cold Brotli compression reduced retained data but could not avoid repeated parsing, graph resolution, index writes, or startup time.

CodeGraph documents `sync` for changed-file indexing in a mutable workspace. That documentation did not establish safe reuse across Git revisions, equivalence to a clean rebuild, or compatibility with cgrmcp's immutable published-snapshot model. The recovered runtime pinned `@colbymchenry/codegraph@1.6.0`; that did not establish which binary was running on any production VPS. Relevant draft evidence included [PR #20](https://github.com/rock-solid-sites/ases-plugins/pull/20), [PR #22](https://github.com/rock-solid-sites/ases-plugins/pull/22), the [CodeGraph indexing guide](https://colbymchenry.github.io/codegraph/guides/indexing/), and the [ASES testing proposal](https://github.com/rock-solid-sites/ASES/blob/proposal/testing-and-assurance-method-2026-11-01/docs/proposals/2026-11-02-testing-debugging-ontology/testing-and-assurance-method.md).

### Source and authority

The experiment applied draft testing and debugging proposals locally. Native `sync` had to be qualified separately before considering a cgrmcp change; the worker's existing `sync` was only a completion fallback after `init`, not cross-commit reuse.

## 2. Claim boundaries and competing hypotheses (frozen)

The six frozen hypotheses asked whether `sync` tracked edits correctly (H1), whether it could leave stale or missing symbols (H2), whether changed-file work was cheaper than clean rebuild (H3), whether no-change sync avoided writes (H4), whether structural edits preserved graph semantics (H5), and whether cross-commit reuse fit cgrmcp's immutable snapshots (H6). H6 was explicitly **not assumed**: a successful native sync could not establish snapshot safety.

The planned discriminators paired warm sync with a fresh rebuild, using no-change, documentation-only, body-edit, add, rename/remove, file-delete, and exported-signature/import-change controls. Queries for distinctive old and new symbols and unchanged symbols were intended to expose stale results and accidental loss of unaffected data. Performance comparisons were to use repeated, alternating runs and report medians and ranges. Speed alone was insufficient: a fast sync with stale graph edges would fail. CLI startup overhead and index-path metadata across new checkouts were identified as alternative explanations.

## 3. Method selected, why, and what would invalidate it

The planned fixture was a deterministic local Git/TypeScript corpus of 160 modules, with a warm indexed workspace and a clean workspace built from the same mutation. The plan called for `codegraph status --json`, machine-readable query and file outputs where available, exact symbol queries, exit and parse classifications, elapsed time, optional RSS, and database size. A known unchanged function and deliberately removed function were instrument controls. Empty output or parse errors were to be recorded as errors, not successful zero-result graphs.

A clean rebuild using the same pinned CodeGraph version was recognized as an imperfect oracle: both paths could share parser or resolver defects. The protocol therefore also required direct assertions of selected source facts and relationships. Any status or serialization discrepancy was to be inspected as a possible instrumentation issue.

Copying an index into cgrmcp was deferred because it would require mutable staging, validity metadata, SQLite WAL-safe copying, version/config invalidation, recovery, and a compatible snapshot derivation contract. The proposed experiment excluded published snapshots, live VPS and Backblaze B2 access, automatic deletion, and deployment.

## 4. Stop conditions, decision thresholds and expected learning

A missing or non-executable pinned CLI meant BLOCKED, without silently upgrading the comparison. Correctness required applicable changed and unchanged controls to agree with both cold rebuild and fixture facts. Any stale symbol or edge failed promotion regardless of speed. Noisy small-fixture performance meant INCONCLUSIVE, not a speedup claim. If sync only worked in one mutable workspace, cross-commit copying required a separate test.

The possible learning outcomes were: correct and worth adapter testing; correct but negligible benefit; incorrect for an important change class; or inconclusive due to environment or instrumentation. None selected a Processor implementation or granted production authority. Candidate derived-result identity would need to account for source commit, engine version, config, parser/graph schema, and index validity.

## 5. Evidence preservation contract

The plan required recording commit, pinned CodeGraph version, fixture digest, case, attempted action, exit and parser status, cold/warm correctness, time/RSS/storage, and CI URL. Execution, evidence qualification, interpretation, authorized decision, and archive recovery were to remain distinct. CI logs alone were not a durable archive; archive state was to remain `ARCHIVE_NOT_VERIFIED` until separate capture and read-back. At preregistration, H1–H6 were OPEN / NOT_RUN; later observations belong in the linked results record.

## Retained research qualifications

The [subsequent historical crosswalk](cgrmcp-engine-scope-migration-results-2026-11-03.md) qualifies the initial synthetic results, instrumentation errors and later real-source failures. The later seeded-service and real-source observations are distinct from this frozen prospective record; no new test is implied.
