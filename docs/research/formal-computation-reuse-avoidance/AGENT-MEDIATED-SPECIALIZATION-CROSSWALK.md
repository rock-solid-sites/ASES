---
title: Agent-mediated specialization and computational reuse
program: EDASES
layer: Research
document_type: Research Planning Crosswalk
status: Draft
authority: Derived
last_updated: 2026-12-06
---

# Relationship and ownership

Operator identified overlap between UNDERCOMP specialized languages and EDASES formal computation, reuse and avoidance. UNDERCOMP-1 relates_to ASES-25. UNDERCOMP asks whether agent operation and maintenance change the economics of specialized software; EDASES asks whether explicit semantic representations establish necessary computation and lawful reuse. Retain separate ownership and shared evidence. Software-only, commodity/virtual execution. This crosswalk advances the existing organization/planning phase, not authorization to launch experiments, select a new engine, replace CodeGraph, or reopen Peritus.

# Pinned prior evidence

ASES source revision: 10db9c111d4e3a1d4e3f83ca852e5f28ca275c19.

- [Research charter](README.md), [source map](SOURCE-MAP.md), [archive synthesis](ARCHIVE-FINDINGS.md#final-baseline-discovery-synthesis--2026-11-28): earlier 135 taxonomy IDs/64 findings, declared baseline scope. Selected excerpts and synthesis read; no comprehensive archive re-audit.
- [CodeGraph experiment results](../../proposals/2026-11-02-testing-debugging-ontology/codegraph-incremental-recomputation-results-2026-11-03.md): 160-module synthetic TS fixture, 7/7 parity after removing misleading default query limits; changed-case medians 0.53 vs 0.82 seconds and 0.64 vs 1.02 seconds sync/clean. One copy-seed case ~31% less wall time. Same engine in both paths limits oracle independence; not CPU-cycle measurements. Later negative case in source map: Go fzf 1.6.0 seeded index missing 14 contains edges vs agreeing clean builds; scoped 1.6.2/extraction 27 controls passed. Exact-commit reuse operational; semantic cross-revision reuse remains research.
- [Revision selection](../../proposals/2026-11-26-codegraph-revision-selection.md) and [operational repair](../../../findings/codegraph-operational-repair-2026-12-01.md): preserve source commit and producer/version identity; do not confuse cache/ref integrity with retrieval coverage; no need to select CodeGraph again or use historical CLI pin as current.
- [Graph-assisted review rubric](GRAPH-ASSISTED-REVIEW.md): representation effects on agent reasoning are already a separate proposed comparison. Do not relaunch or duplicate it.
- Archive OP-01 r1 owner reconciliation: ordinary search supported 14/16 strict answers versus index-assisted 13/16, both selected 42 candidate links; index links all wrong at tested tree. A richer representation does not automatically improve retrieval. Coordinator grading/known key, no blinded answer generation or measured reading time; no general index rejection.
  
# Crosswalk to existing finding IDs

| Concern | Existing finding IDs | Agent-mediated specialization question |
|---|---|---|
| Representation and reuse validity | AD-018, AD-036, AD-046, AD-059 | Can typed operations make claim-relevant identities, semantic dependencies, and lawful equivalence explicit and maintainable? |
| Incremental evaluation | AD-027, AD-030, AD-040 | Can domain semantics express dependencies, completeness, discontinuities and early cutoff without rebuilding unnecessarily? |
| Effects and authority | AD-044, AD-047, AD-063 | Can constraints restrict actual effects and define replay safety, separately from result identity? |
| Lifecycle and control-plane costs | AD-048, AD-052, AD-064 | Is net cost lower after agent inference, optimization, metadata, maintenance, validation and recovery are counted? |
| Knowledge sufficiency | AD-031 | Can stable domain vocabulary reduce repeated interpretation while preserving decision-relevant distinctions? |

# Literature leads

- Mokhov, Mitchell, Peyton Jones, Build Systems a la Carte: Theory and Practice (2020), https://simon.peytonjones.org/build-systems-a-la-carte-theory-and-practice/ : separates scheduling and rebuilding; minimality, dynamic dependencies, verifying traces, early cutoff. Build-system-specific notions of minimality are not universal cost optimality.
- Hammer et al, Adapton (PLDI 2014), https://matthewhammer.org/adapton/ : composable demand-driven incremental computation. Memoization/observation boundary; actual applicability depends on workload and representation.
- Cai et al, Incremental Lambda Calculus (PLDI 2014), https://inc-lc.github.io/ and https://arxiv.org/abs/1312.0658 : static differentiation producing incremental programs; correctness qualified to formalized language/primitive semantics. Distinguish automatic transformations from manually authored change algorithms.
- Willsey et al, egg, https://egraphs-good.github.io/ ; Nandi et al, rewrite rule inference (2021), https://doi.org/10.1145/3485496 : equality saturation and cost-based extraction; domain rules, side conditions and cost model must be correct. Search may itself cost more than avoided work; no claim of unrestricted optimality or universally safe rewrites.

These are literature leads reviewed at abstract/excerpt/project level, not completed critical full-text audits; reconcile with existing source register before assigning novel technique IDs.

# Discriminating questions for a later authorized comparison

1. Start with the existing observed CodeGraph workload and retained receipts. Is there a specific unmet obligation beyond existing exact-commit caching and native incremental sync? Distinguish source identity, semantic dependency closure, graph query equivalence, required verification and authority to reuse.
2. Compare ordinary agent-managed implementation, existing typed schema/IR with deterministic engine, and specialized DSL only if a concrete missing capability justifies language engineering. Hold agent assistance, workload and acceptance oracle equivalent. Separate representation, algorithm and language syntax. No mandatory new DSL.
3. Cover changes to source, parser/extractor/tool configuration, dependency edges and requested outputs. Preserve both historical false discrepancy (truncation) and genuine missing-edge negative control. Evaluate unchanged observable outputs and changed dependencies; unknown completeness forces conservative verification/recompute.
4. Account for setup/cold/warm repeated workloads, total machine/inference cost, intermediate storage, verification, invalidation, recovery, remote transfer, human effort, and effect/authorization correctness. Retained evidence may be reused only under its own scoped validity and authority. Do not truncate tasks or introduce arbitrary time/token budgets to make measurements convenient.
5. Establish whether a smaller representation is sufficient for each demanded computation before choosing an optimization. If normal deterministic tools already supply necessary work/validation, reject redundant agent reasoning or tooling.

No experiment case selected, no run commissioned, no new model inference or production change. When EDASES planning completes and operator authorizes trials, use the existing admission method and owner-controlled records; no parallel lab.

## Project-derived test planning (2026-12-08)

[Performance investigation and specialization plan](PERFORMANCE-INVESTIGATION-AND-SPECIALIZATION.md) records later candidate selection and the parallel methodology extraction; existing evidence retains its scope. No dispatch.

## Specification-first Resource Solver candidate (2026-12-09)

Operator proposed selecting computational representations per semantic function rather than a single implementation language for the entire already-designed system. [Resource Solver decomposition and bounded representational pilot](../../../research/resource-solver/specification-first-20261209/DECOMPOSITION.md) crosswalks 18 obligations against the existing specification, distinguishes semantic from execution boundaries, and identifies typed multiple interpretations, relational evaluation, specialization and reuse as candidate techniques. The [pilot results](../../../research/resource-solver/specification-first-20261209/PILOT-RESULTS.md) compare pure Python and SQLite SQL against 780 prelabelled synthetic multi-account eligibility cases; both matched, two deliberate omitted/incorrect guards were detected. No performance or production conclusion, no language/IR selection, no Haskell run. ASES-39 owns the specific integration experiment; ASES-25 and UNDERCOMP-1 share results within their separate research scopes. This adds a candidate qualification slice, not a replacement for the December 8 project experiment order or a new standalone lab.
