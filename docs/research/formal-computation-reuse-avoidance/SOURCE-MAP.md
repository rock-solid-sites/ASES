---
title: Formal Computation — source map and initial reconciliation
program: EDASES
layer: Research
document_type: Research Source Map
status: Experimental
authority: Derived
canonical_repository: ases
last_updated: 2026-11-26
---

# Earlier work and current evidence

Planning-phase reconciliation: August source and selected September/October/November discussions have now been reviewed alongside current repository evidence. This is a scoped source reconciliation, not an exhaustive corpus audit. The distinction between a research lead, proposed mechanism, measured result and adopted method is essential. Private archive pointers are in WNASES-32, not public transcript copies.

## Earlier questions recovered

| Study | Surviving question | Status |
| --- | --- | --- |
| Universal Caching & Computation Reuse / Unified Caching Model | Can reusable verifiable artifacts avoid repeated work across domains? Candidate identity: input + environment + transformation + evidence. Reconcile domain-specific rules before common primitives. | August C-043 and September Unified Caching Model reviewed; no adopted universal cache |
| Merkle Schemes | Can content-addressed recursive structures support precise identity, sharing and demand-driven evaluation? | Research idea; operator confirmed no actual work as of Nov 12 |
| Transitive Frontier | Can changed dependencies define the minimum affected computation boundary? | Research idea; operator confirmed no actual work as of Nov 12 |
| AST Efficiency | What structural results can be retained or incrementally derived? | Source reviewed; cheap checks, recomputation state, and up-front computation; now compare with actual operational CodeGraph |
| Tidepool Dive | Can typed IR, composed effects, optimization and compilation share verifiable intermediate results? | Historical discussion reviewed; reusable deterministic composition and routing remain research; external claims need verification |
| ExoMonad | What can composable typed execution contribute to reusable computation? | Historical discussion reviewed; graph-derived work relationships and bounded deterministic processing; no established adoption of donor |
| Typed Effects, Constraints & Compiled Execution | Can domain-specific representations and explicit effects make composition and verification easier? | Earlier research cluster, source reconciliation pending |
| Inference/context reuse | Which input/context transformations preserve reusable inference work and at what correctness cost? | CLM discussion reviewed; approximate suffix reuse distinguished from exact validity; external performance claims require source verification |

Earlier discussion sources are not represented as publicly available or independently audited. Confirm exact archive provenance and recover prior reasoning before claiming novelty or completed experiments.

## Current CodeGraph baseline — active use, open research

CodeGraph is selected for structural source analysis; the [current skill](../../../skills/current/codegraph-repository-research/SKILL.md) defines the portable executor and evidence requirements.

Research opportunities now arise from real use: whole-index reuse versus cross-commit partial reuse; precise dependency and producer identity; safe invalidation/retention; avoiding redundant graph queries or analysis when evidence remains valid; measuring total analysis cost including retrieval, indexing, transfer, query and agent reasoning. Preserve accepted operational workflow and previous counterexamples. Investigate improvements separately, not as a new selection or obsolete service migration. Historical source review should supplement this living baseline, not reset its maturity.

## Verified repository evidence and research transfer

| Evidence | Observation | Limitation / implication |
| --- | --- | --- |
| [CodeGraph historical reconciliation](../../proposals/2026-11-02-testing-debugging-ontology/cgrmcp-engine-scope-migration-results-2026-11-03.md#local-reconciliation-historical-indexing-identity-and-continuity-research-2026-11-26) (blob cf1a5f23a72373d62155d240ea3a2a90e37679ba) | Two corrected 7/7 synthetic TS comparisons; changed-case medians 0.53 vs 0.82 s and 0.64 vs 1.02 s. Cross-checkout seed + sync 0.693 vs 1.01 s. | Same-engine clean comparison not independent semantic proof. CLI truncation initially produced false discrepancy. |
| Same historical source, real-source controls | Go fzf seeded 1.6.0 graph had 14 missing contains edges vs two agreeing clean builds. Scoped 1.6.2/extraction 27 controls passed. | Preserve actual negative result; version, extraction and dependency identities matter. No general incremental correctness claim. |
| Same historical source, repeated optimization | 15 alternating trials: 866 vs 1,116 ms median index work, 7.89 vs 8.77 MiB unique allocated storage; 6.48 vs 6.46 s total MCP test. | Local computation reduction did not imply end-to-end speedup. Old service retired; no migration reopening. |
| [Current CodeGraph revision selection](../../proposals/2026-11-26-codegraph-revision-selection.md) (blob 0f380de124ae26d4d0072db4def1dee587974243) | Verified same resolved commit reused across tag/SHA and branch/default alias. Cache key includes repository/resolved commit/producer version/platform. | Whole-index identity, not proof of partial or semantic cross-commit reuse. Active route owner unchanged. |
| [Kernel-0 shared handover](../kernel-0/One-handover-across-resource-owners.md) (blob 4910c60f13992714114d7effc8020623206583e6) | Exact finite one-replacement witness agreed with permutation oracle on 100,800 cases; 2,304 pass separate local witnesses but fail combined. | Local correctness insufficient; shared eligibility is a cross-component constraint. Bound excludes multi-resource reads, shared capacity and other global constraints. |
| [Comparative implementation proposal](../Comparative%20Implementation%20Research%20and%20Upstream%20Contribution%20Proposal%202026-11-25.md) ([composition extension commit](https://github.com/rock-solid-sites/ASES/commit/ca8205670540e80e34c32bc05c28b9ffc2a7df4b)) and [T03](https://github.com/rock-solid-sites/extensions-comparative/blob/main/results/2026-11-26-t03-composed-slot.md) | Native 16/16 + 12/12; composed 4/4 including duplicate-effect oracle control. | Synthetic effect/transport/storage; no full HTTP/auth, real provider acceptance, full persistence or exactly-once proof. Existing owner work WNCHATWS-4 is not duplicated. |
| [State-Model Applicability and Reuse Method](../../methodology/State-Model%20Applicability%20and%20Reuse%20Method.md) (blob b2d972fa56f0548da3e954b4e1c05ebf2f4ff32a) | Existing active method already selects model suitability and transferable verification mechanisms. | Related governing source, not adopted universal formal computation methodology. |

## Synthesis: hypotheses, not conclusions

An artifact identity is evidence of sameness only relative to a specified transformation and relevant environment. A cache hit can be invalid if a semantic dependency is omitted. Equality of outputs may be adequate for a particular observation but not for effect authority, freshness or provenance. Validation can cost more than rerunning. Separate dependency completeness, result validity, permission to reuse, and measured benefit. Composition adds compatibility of assumptions, shared effects/constraints and evidence boundaries; component proofs do not automatically combine. Avoid building a generic mechanism before characterizing these conditions in each domain.

## Deferred research directions

When the planning phase is complete and further investigation is authorized, consider a formal description of the recorded CodeGraph incremental-vs-clean test, including the Go negative case, and compare it with ordinary reasoning. Kernel-0, comparative composition and graph-assisted review are related research subjects, not immediate experiments or duplicate tasks.

Primary literature leads for later verification: Meijer/Fokkinga/Paterson on recursion schemes; Hinze/Wu/Gibbons on structured recursion; typed embedded DSLs/tagless-final; Foster et al. on lawful bidirectional transformations. Literature review not yet completed.


## Step 1 — prior research reconciled with current capabilities (2026-11-26)

**Scope:** Organization and planning only. Reviewed the original [August caching discussion C-043](https://github.com/rock-solid-sites/foundation-ASES/blob/main/corpus/conversations/C-043__edases-topic-caching.md) (blob dca4fccb8351ebc8fdaae0b99f9363df99918342), including the user-supplied original Tidepool brief and nine-domain decomposition; selected archived discussions Unified Caching Model, AST Efficiency, ixyk, Tidepool Dive, ExoMonad, State Machine Determinism, Prime Agent, EDASES Optimizations, CLM, Blaze Incremental Rust Builds and Rust Compilation Costs. Private source members and hashes are retained in WNASES-32. These establish historical reasoning and user decisions, not independent verification of external donor claims. Current repository evidence below is separately qualified. No experiment preparation or dispatch.

### Recovered research decisions and boundaries

- August objective: avoid work rather than merely accelerate it; prefer safe reuse or partial recomputation, then assess shared/offloaded computation and local efficiency. Local cacheability and safe cross-user shareability are separate. Include identity, semantic invalidation, provenance, trust, storage, portability, maintenance, graceful misses and composition. The four-part identity (input, environment, transformation, evidence) is a candidate model, not sufficient conditions for every domain.
- September Unified Caching Model: deterministic computation wherever practical, cheap validity checks before expensive work, model reasoning only when justified. Preserve failed approaches and negative results with scope, not permanent universal exclusions. Give fresh agents only task-relevant established knowledge. The ixyk discussion specifically asks which minimum changes must be observed for safe reuse; measuring saved observation and reasoning work matters as much as cache hits.
- AST Efficiency: pay worthwhile derivation cost up front to avoid repeating it on users' machines. Distinguish known-valid, partially affected and unknown derivations; cheap tests may establish none/some/all recomputation needed. Compose applicable checks. The historical Processor proposal separated expensive computation from continuous observation to avoid interfering with Observer's monitoring. Tidepool and ExoMonad discussions explored deterministic routing/processing and composed work/effect graphs, not adoption of their implementations. Preserve the separation of responsibilities as a research question, not an assertion that a Processor subsystem currently exists or is mandatory. Do not revive old Crosslink-based implementation or duplicate existing project tracking.
- Validity versus authoritative state: September Unified Caching Model explicitly explored deriving readiness/status from validated facts (e.g. current implementation + valid test evidence + outstanding review) instead of maintaining a second mutable status. Explicit authority, concurrency, atomic transitions and settlement are different and cannot be replaced by a derived predicate. Historical state/transition/time discussions are not current kernel primitive definitions; current ISOLATE/CONNECT/ORDER are kernel-level only. [Current state-model applicability method](../../methodology/State-Model%20Applicability%20and%20Reuse%20Method.md) retains suitability-based model choice; Kernel-0 owner research retains authority.
- Prime Agent: exact reuse, selected replay, summary, cheap recomputation and fresh reasoning are distinct context reconstruction options; evaluate net work saved rather than shifted to another component. CLM: approximate reuse of stale context-derived state is not exact deterministic reuse; success-conditioned efficiency and task fidelity are useful research questions, external reported measurements not verified here.
- EDASES Optimizations explicitly preferred eliminating computation over broad evolutionary optimization; related formal leads included event-driven computation, incremental computation, memoization, partial evaluation, approximate computation (simulation), correctness by construction and minimal kernels. System-1 classification/decision architecture is related but distinct. Merkle Schemes and Transitive Frontier remain uninvestigated leads per November Rust discussion. Rust compilation/safety lower-bound research is independently owned, not a kernel or execution-engine component.

### Nine original domains — present reconciliation

| Domain | Current capability/evidence (scope) | Remaining question |
| --- | --- | --- |
| Compilation/build | Historical Blaze/Rust compilation surveys; independent Rust Safety Foundations programme; ordinary build/dependency mechanisms are not proof of cross-agent reuse | Minimum work to establish language/compilation guarantees, cross-worker artifacts, exact toolchain/config identity; no benchmark or adoption claim |
| Formal verification/analysis | Kernel-0 finite shared-handover result, current state-model suitability method | When can proof/check results transfer, what shared assumptions require rechecking, what minimum evidence is sufficient? |
| Agent cognition/knowledge | Task-scoped handoff and durable source routing are adopted practices; [Knowledge Index prototype](../../../scripts/knowledge_index/README.md) merged as experimental research, 49/49 scoped tests, 198 nodes/314 candidate edges/87 diagnostics; benchmark and deployment not established; Projektor reciprocal topic navigation and manual related-work flags exist | Avoid redundant discovery and reasoning, recover negative knowledge with provenance, distinguish factual reuse from lossy summary; cross-chat automatic discovery unproven |
| Execution | Work Unit identity/tenure and owner-boundary research; current agent admission rules; Resource Solver remains experimental/advisory | Which deterministic work is reusable vs effectful/authority-dependent, exact replay vs fresh effects, preserve custody and recovery; do not assume historical Processor adopted |
| Testing | [Testing/assurance source map](../Testing%20and%20Assurance%20Source%20Map.md), current review rules, experimental lab and actual comparative T03 evidence | Transfer test instruments, evidence reuse and selective retesting without reducing assurance; graph-assisted review rubric deferred |
| Dependencies/environment | CodeGraph exact repo/commit/producer/platform keys, pinned donor manifests and environment constraints; Resource Solver account/entitlement snapshot is not live capacity | Complete relevant dependency/environment identity, safe invalidation and sharing; avoid repeated capability checks only when evidence remains current |
| Model/inference | Historical CLM/partial-cache discussion, current capability/routing observations; no verified deployment of suffix reuse | Exact vs approximate inference reuse, cost of retained context, task fidelity and permissions; distinguish subscription, actual inference costs and local resources |
| Repository/semantic infrastructure | CodeGraph adopted, portable execution and verified archive reuse; actual historical incremental positive and negative cases; Knowledge Index remains experimental | Cross-commit semantic frontier, query/evidence reuse, graph vs source reasoning, cache retention and independent completeness checks |
| Distributed/shared computation | Operational remote CodeGraph indexing/restore; approved exact-key deletion; [Resource Solver reconciliation](../Resource%20Solver%20Specification%20Reconciliation%202026-11-02.md) distinguishes feasibility, funding, identity and admission | Where upfront/shared work reduces aggregate and local cost at equivalent guarantees, trust/isolation, portability and break-even; offload does not necessarily reduce total computation |

### Consequences for later planning

The old research is not merely an idea list: current operational CodeGraph demonstrates exact commit-scoped reuse and remote computation, prior incremental failures show dependency completeness matters, and Kernel-0 supplies a concrete limit to compositional proof reuse. The August C-043 also records an actual cross-chat recall failure despite a recent named source; current related-work flags are an interim mechanism, not evidence that automatic discovery has been solved. Retain these distinct maturity/evidence dimensions in step 2. Hylomorphisms, typed DSLs, lawful lenses and compositional contracts are additional candidate formal tools that may explain or constrain these already-recovered problems; not a replacement for them.

**Outstanding reconciliation:** the earlier Tidepool thread has been located and the reproduced brief matched in the restricted source reconciliation (retain the original and subsequent discussion as distinct records; restricted provenance remains in the audit evidence). Outstanding: exact source of Typed Effects, Constraints & Compiled Execution and Content-Addressed Computation, Caching & Knowledge Maintenance labels; complete review of alternate branches/attachments in archives, external source claims and newer owner-specific evidence. These gaps are recorded, not blockers to organizing the research programme. No exhaustive archive completeness claim. Step 2 is organizing distinct areas of study; do not commission cases, experiments or reviewers during the current planning phase.
