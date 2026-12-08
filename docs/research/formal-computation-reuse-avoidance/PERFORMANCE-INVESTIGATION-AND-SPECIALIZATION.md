---
title: Project-derived performance investigation and agent-mediated specialization
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Planning Crosswalk
status: Draft
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/formal-computation-reuse-avoidance/README.md
  - docs/research/formal-computation-reuse-avoidance/AGENT-MEDIATED-SPECIALIZATION-CROSSWALK.md
related_documents:
  - docs/research/Testing and Assurance Source Map.md
  - docs/proposals/2026-11-02-testing-debugging-ontology/codegraph-incremental-recomputation-results-2026-11-03.md
last_updated: 2026-12-08
---

# Project-derived performance investigation and agent-mediated specialization

Operator decision, 2026-12-08: extract two complementary research tracks from Mark Erikson's Immer presentation; qualify using software we actually use or expect to use, not Immer. Accessible Sans-AI is excluded from this campaign. Draft test planning, not adopted policy, dispatch, production change or a new standalone lab.

## Source and transfer boundary

[Written presentation](https://blog.isquaredsoftware.com/presentations/2026-09-immer-perf/?view=article), sections 15–38; [investigation #1152](https://github.com/immerjs/immer/issues/1152), [benchmark PR #1163](https://github.com/immerjs/immer/pull/1163), [optimization #1164](https://github.com/immerjs/immer/pull/1164), [finalization #1183](https://github.com/immerjs/immer/pull/1183), [array methods #1184](https://github.com/immerjs/immer/pull/1184). Zurich recording published December 7; no captions retrieved. Presentation reports 40.4% average elapsed-time reduction, including one 15.3% regression; not independently reproduced. Transferable techniques: invariant caching, recording work instead of rediscovering it, conditional abstraction bypass, isolating causal changes with representative benchmarks and profiles. Preserve correctness guarantees and account for bookkeeping; mean reductions are not aggregate throughput.

## Ownership

- ASES methodology/testing and assurance: automate evidence-driven performance investigation. Establish baseline and instrument validity; profile actual behavior, hypothesize, isolate changes, verify and retain negative results. Apply ASES-7/13 where adopted; methodology changes require separate review.
- EDASES formal computation, reuse and avoidance (ASES-25) and Underutilized Computing Concepts (UNDERCOMP-1): test whether agent-managed specialization can remove runtime work imposed by human development constraints. EDASES owns necessary computation and lawful reuse; UNDERCOMP owns implementation and maintenance economics. Share evidence without merging ownership; see the existing [crosswalk](AGENT-MEDIATED-SPECIALIZATION-CROSSWALK.md).

## Project mapping (proposed order, not diagnoses)

| Priority | Project | Experiment | Correctness oracle |
|---|---|---|---|
| 1 | ConverteRSS | Redundant decoding, intermediate buffers, fusion and format specialization | Independent decode; frozen size, perceptual, color and metadata limits; source safety |
| 2 | Conversation archiver | Single-pass parsing/indexing, incremental or format-specialized handlers | Canonical content, identity/order, malformed-input and preservation controls |
| 3 | CodeGraph | Measured incremental frontier, shared parsing, specialized queries | Complete untruncated graph and source assertions; invalidation controls |
| 4 | Website tooling (MbD/RSS) | CSS/native versus optimized JS, build-time and generated paths | Visual, interaction, accessibility and animation equivalence |
| 4 | Generative art | Seeded renderer, fusion, invariant geometry | Seeded output or frozen numerical/visual tolerance |
| Later | Falsework | State/history retrieval, incremental projections, orchestration | Replay lifecycle, authority, ordering and durable state parity |
| Later | RSStorage | Incremental metadata/index and query specialization | Exact catalog, isolation, quota, freshness and transfer correctness |

Project-owned notes contain detailed candidates; private source, customer data and conversation bodies stay in authorized stores.

## Common test protocol

1. Reconcile existing evidence, select a concrete gap, freeze question, hypothesis, source/toolchain and input hashes, contract, acceptance tolerances and workload before execution.
2. Compare A existing, B conventionally optimized, C agent-generated specialized, D reusable generation and verification. Separate algorithm, language and representation effects; use best available existing controls. Test D on a held-out requirement change without bespoke manual rescue.
3. Qualify instrumentation with known positive/negative controls (red then green); for diagnostic ability use blinded known defects. Use independent differential/property/adversarial oracles, report every constraint violation; do not average away regressions. Check completeness and measurement overhead.
4. Repeated interleaved same-host cold/warm/change runs: CPU, wall time, allocation/RSS, I/O, transfer/storage, initialization, invalidation as applicable. Count development, regeneration, validation and maintenance costs; report break-even and uncertainty. Retain raw profiles, machine-readable measurements, exact commands/revisions/diffs and failures.
5. Reuse owner harnesses, authorized cloud compute and approved model routes; no arbitrary inference time/token windows, no paid fallback or heavy VPS runs. Apply adopted independent review requirements. Static graphs and runtime profiles are complementary; integration not prerequisite.

## Reconciliation

Existing [CodeGraph incremental results](../../proposals/2026-11-02-testing-debugging-ontology/codegraph-incremental-recomputation-results-2026-11-03.md) show scoped benefit and a false failure from default query truncation; later genuine missing-edge case in the crosswalk. No repeat of historical selection. Image conversion and website experiments already exist: extend only unanswered questions. Archive OP-01 shows richer representation need not improve retrieval. Survey existing profiling, staging, partial evaluation, fusion and incremental tools before building new infrastructure. Next: select a concrete gap in each owner project and preregister; no tests run in this checkpoint.
