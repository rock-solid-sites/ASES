---
date: 2026-11-03
type: preregistered follow-up discrimination
status: diagnostic plan, before new diagnostic CI
parent: cgrmcp-index-seed-real-repos-crash-preregistration-2026-11-03.md
---

> **Historical status (2026-11-26):** This is a preregistered diagnostic plan. The [actual diagnostic and version-isolated observations](cgrmcp-real-source-crash-results-2026-11-03.md) preserve the 1.6.0 14-edge failure, 1.6.2 scoped non-reproduction and unresolved exact cause. Do not rerun this plan merely for reconciliation.

# Go fzf edge-count discrepancy — prediagnostic hypotheses

The first real-source matrix, [run 41701139522](https://github.com/rock-solid-sites/ases-plugins/actions/runs/41701139522), found a substantive discrepancy on pinned `junegunn/fzf` commit `99bfd5aa0f66133d7dcfbf18f8044eb765f04649`. Seeded and clean indexes each contained 116 indexed files, 2,925 nodes, the same kinds/languages and extraction version, but the seeded index had **13,091** edges versus **13,105** in the clean build (14 fewer). This was a **FAIL**, not a speedup or successful inconclusive result. Earlier TypeScript and Rust cases passed triplicate comparisons; those results did not excuse the Go discrepancy.

## Competing explanations, selected cheapest tests

- **G1, incremental-specific lost edges:** independent fresh indexes agree on their edge multiset, while seeded `sync` reproducibly lacks source/target relationships. Repeat clean build and canonical SQL multiset diff; if supported, do not promote Go index reuse.
- **G2, nondeterministic upstream resolution:** clean builds of the same pinned source disagree. Compare full clean-A versus clean-B multisets, then seeded against both, recording exact relationship fingerprints.
- **G3, comparison instrumentation defect:** differences reflect paths, generated IDs, metadata or timestamps rather than semantics. Canonicalize by `edges.kind`, source/target qualified names, paths, kinds and relationship coordinates. Preserve duplicate counts as multiset evidence; compare raw edge counts before normalization.
- **G4, changed-dependency regression:** isolate caller/reference edges in changed Go files with SQL, then cross-check direct source facts and exact full-CLI callers/callees before attributing cause to CodeGraph `sync`.

The planned discriminator held CodeGraph **1.6.0** unchanged, used identical immutable revisions and the same GitHub CI runner type. One clean-twin/seed triplet was the initial cheap test, not a statistical conclusion. It would print bounded difference samples while retaining complete counts. If SQLite schema was incompatible, record BLOCKED and inspect `PRAGMA table_info`; never silently upgrade or patch CodeGraph. Explicit query limits were required because upstream caller lists truncate by default. Preserve the original failing run.

**Decision constraint:** zero tolerance for unexplained graph differences. Real-source parity remained a failing gate even if median timing was favorable. This diagnostic authorized no production use, code merge or ASES-wide Processor semantics.
