---
title: cgrmcp Index Seed — Observations and Evidence Qualification
program: ASES / EDASES
document_type: Experiment Result and Decision Record
status: Preliminary outcomes; further controls in progress
authority: Research (not ASES-wide acceptance)
date: 2026-11-03
preregistration: cgrmcp-index-seed-hypotheses-2026-11-03.md
project_branch: experiment/cgrmcp-index-seed-2026-11-03
---

# cgrmcp copied-index reuse — empirical record

**Historical status:** This is a development research record. The feature remained off by default; the work grants no production release or deployment authority. Later actual Go failure, version-isolated controls, repeated optimization, and native backup stress are discussed in the [historical crosswalk](cgrmcp-engine-scope-migration-results-2026-11-03.md#local-reconciliation-historical-indexing-identity-and-continuity-research-2026-11-26). The legacy MCP is retired. The [prospective hypotheses](cgrmcp-index-seed-hypotheses-2026-11-03.md) and original [CodeGraph preregistration](codegraph-incremental-recomputation-preregistration-2026-11-03.md) remain distinct from these observations and [CodeGraph results](codegraph-incremental-recomputation-results-2026-11-03.md).

## 1. Implementation and experimental identity

Draft [PR #24](https://github.com/rock-solid-sites/ases-plugins/pull/24), stacked on unmerged #23, #22 and #20, added a disabled-by-default `CGRMCP_REUSE_INDEX=1` experiment to recovered JavaScript cgrmcp with CodeGraph **1.6.0**. It searched for a ready snapshot matching canonical URL, Git object-ID length, and exact engine version, then used a read-only SQLite online backup in a Node child bounded to 20 seconds to seed a new staging checkout. It did not modify or hardlink the published source snapshot. After sync, status had to be complete with zero pending changes/refs, matching engine and extraction versions, and no rebuild recommendation. Invalid seeds or failed sync discarded only the staged index and used clean initialization. Candidate search was bounded, and decisions were recorded in `index_seed` manifest provenance.

`quick_check` checks SQLite structure, not graph semantics; seeded and cold builds can share upstream CodeGraph errors. A 16-hex truncated URL hash alone was insufficient, so exact canonical URL comparison was added. Node 22 `node:sqlite` was experimental. The feature required explicit opt-in and was never production-authorized.

## 2. Evidence chronology and failure classes

| CI evidence | Observation and classification |
| --- | --- |
| [41687153451](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41687153451) | Recovered-source provenance ran after `npm ci`; new `node_modules` files appeared unexplained. **FAIL: test-order instrumentation defect.** |
| [41687285580](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41687285580) | Three unit cases supplied fixture `stage` rather than API `stagePath`; separate real SQLite backup probe passed. **FAIL: fixture parameter defect.** |
| [41687384827](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41687384827) | First full MCP seeded case failed closed with `invalid_identity_or_engine`; cgrmcp URL parsing showed a 16-hex canonical URL hash, not the assumed 64. **FAIL: candidate identity mismatch.** |
| [41687580529](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41687580529) | Repaired identity/version/WAL unit controls and first seeded two-commit MCP test passed, as did independent cross-checkout parity. Backup was about **2.5 MiB / 49 ms**, old DB SHA-256 unchanged; wrong engine skipped. **PASS in isolated TypeScript scope.** |
| [41688090471](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41688090471) | Direct CodeGraph CLI symbol positive/negative checks passed on old/new snapshots. A corrupt staged SQLite copy was rejected after failed sync; clean index built and queried. **PASS: fallback/oracle qualified.** |
| [41688690001](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41688690001) | Eight unit controls, two-commit baseline/reuse, invalid-engine and corrupt-stage recovery, restart, and independent TypeScript parity passed. Engine/extraction compatibility, full canonical URL identity, and stable source hash were explicit. **Development acceptance only.** |

The later CLI checks extended evidence beyond transport: original and modified commits returned different expected symbol sets and both remained usable after restart. Earlier failed episodes remain failures, not retroactively converted to passes.

## 3. What the performance evidence actually says

In [41688090471](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41688090471), `repo_status` polling at roughly 600 ms intervals measured full rebuild at **1.97 s** and seeded path at **1.98 s**. That does not show faster task completion.

Worker-local timing in [41688690001](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41688690001) measured full indexing at **954 ms**, seeded sync at **769 ms**, and backup at **55 ms**: **824 ms** combined, about **14% less measured work in one run**. Corrupt-seed fallback took **1,183 ms** worker work plus **64 ms** backup, preserving correctness at extra cost. These are not CPU usage, provider billing, total savings, or a robust multi-run median. Two ready indexes still occupy two databases: reuse reduced reprocessing, not retention storage.

The November 3 addendum reported [41689657899](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41689657899), development commit `d16f68aec5c1a5df13f68fa7c328bff780abfe81`: historical-source provenance, eight unit/fault controls, TypeScript baseline and seeded two-commit/restart sequences, incompatible-version rejection, corrupt-stage fallback, source/graph oracles, cross-checkout integrity, and two generalization controls passed.

A synthetic 74-file Go two-revision fixture measured seeded sync **503 ms** versus clean initialization **788 ms**, with about **2 ms** copy overhead; graph status, symbols, added/removed file, direct symbols, and a caller relationship matched fresh reference. This did not resolve CodeGraph 1.6.0's known Rust module-scope issue or establish arbitrary Go extraction correctness. A tiny TypeScript fixture measured **1,190 ms** clean versus **988 ms + 39 ms** backup, about 14% less measured work in one sample; the hypothesis that tiny repositories must be slower was not supported in that sample. A 160-module TypeScript class measured **1,991 ms** clean versus **1,029 ms + 54 ms** backup (about 46%), compared with an earlier same-class 954 ms versus 769 + 55 ms (about 14%). Variability rules out a predictive speedup claim; more sizes and repeated runs are needed.

Reuse selection additionally required exact canonical repository URL (not just the 16-hex hash), Git object-ID format, and compatible engine/extraction versions; unit controls covered short-hash collisions and priority among compatible prior commits. An opt-in flag was documented in recovered runtime README/`.env.example`.

## 4. ASES Processor connection

The proposed generic result-reuse substrate would record source identity and versioned derivation conditions: canonical repository, Git object format and immutable commit, CodeGraph binary/version/extraction schema, prior result identity, trusted backing DB state, independently checked dependency changes, and next-result completeness evidence. `index_seed` was a project-local example, not an adopted Processor schema or Kernel-0 requirement. Admission, inexpensive validity checks, recomputation, and cost accounting are separate; backup/validation can offset saved indexing, while failed fallback can cost more. The useful next decision was a measured reuse-or-rebuild threshold across representative sizes, languages, and repeated runs, not a presumed global efficiency gain.

## 5. Remaining falsifiers, preservation and decision

At initial authorship, synthetic Go generalization and tiny-fixture cost controls were pending; the later addendum qualifies only those narrow controls. Real repositories, synthetic Rust, concurrent cross-process writers, sustained WAL churn, backup-boundary process crash, disk/RSS accounting, parser upgrades without semver change, repeated-run variability, and outcome-level agent work remained untested or unresolved. Version gating was conservative, not cryptographic executable identity; source-read-only backup and a WAL unit case did not prove cross-process correctness.

Recommendation was to keep the mechanism off by default on the unmerged development PR, investigate changed-file ratio, indexing duration, and backup/validation cost, and consider a later optional Processor decision record. No production service change, deletion, B2 transfer, or automatic artifact eviction was authorized. Durable CI archive read-back remained `ARCHIVE_NOT_VERIFIED`; GitHub Actions logs and repository commits were direct/native evidence, not independent long-term archive read-back.

## 6. Later results addendum — 2026-11-03, after the initial record

The later Go and tiny-fixture passes narrow the earlier pending status only as described above. The evidence supports continued H/S research with an isolated off-by-default mechanism. It does not authorize production release, merge, or an automatic reuse threshold. Remaining consequential falsifiers included real repositories, larger/sustained WAL writers, process-kill boundaries, cross-process access, resource/I/O monitoring, engine/extraction changes, and outcome-level agent work. No Backblaze B2 upload or deletion occurred; `ARCHIVE_NOT_VERIFIED` remained.

## 7. Executing-binary identity guard — later development correction

Review found that `CGRMCP_ENGINE_BIN` could select an arbitrary CodeGraph binary while the manifest resolver preferred the installed npm package version. Package version alone therefore did not establish executable identity. The experimental opt-in was changed to reject `CGRMCP_REUSE_INDEX=1` when an explicit `CGRMCP_ENGINE_BIN` override is set; the normal custom-engine route remained available with reuse disabled. A paired negative/positive configuration test was added on the development branch, with its CI execution separately qualified rather than assumed from earlier green runs.

The experiment illustrates that derivation version should identify the component that actually executed. Executable digest attestation, parser/extraction-schema identity, and cross-version migration remained future research; no global provenance schema was adopted.
