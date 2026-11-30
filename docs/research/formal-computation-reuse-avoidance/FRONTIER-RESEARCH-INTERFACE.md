---
title: Frontier research operational interface
version: 0.1.0
program: ASES
layer: Research
document_type: Design Document
status: Draft
authority: Derived
canonical_repository: ases
related_documents:
  - docs/methodology/ASES Task-Scoped Information and Handoff Method.md
  - docs/research/experiment-register/ADMISSION-MECHANISM.md
  - docs/research/kernel-0/substrate-reduction/Combined-event-level-realization.md
  - docs/research/formal-computation-reuse-avoidance/ARCHIVE-FINDINGS.md
  - tools/researcher-harness/PROJECT.md
last_updated: 2026-11-30
---

# Frontier research operational interface

**Tool subproject (2026-11-29):** the operator commissioned the standalone [Researcher Harness](../../../tools/researcher-harness/README.md) under ASES, tracked in Projektor RSRH and Work Notes WNRSRH. The implementation and verification records live there; this document remains the research/design antecedent, not a second implementation home. The quick-fix baseline does not establish remote autonomous delegation.

**Project promotion (2026-11-30):** [Researcher Harness — Project Charter](../../../tools/researcher-harness/PROJECT.md) is the authoritative scope and ownership record for the individual ASES project. This document retains design rationale and historical proposals, not the implementation's current readiness or a second project charter.

**Decision under investigation:** Can a frontier researcher spend substantially less scarce inference on routine research work while preserving the independence, scientific meaning, assurance and continuity of its investigations? Operator requested interface design before the next expensive run. This is a proposed task view and qualification plan, not an approved execution service, frozen build packet, new experiment authorization, or Kernel-0 architecture change. Public Lean plugin investigation is deferred to ASES-30.

## 1. Evidence and inherited boundaries

The [substrate run](https://github.com/rock-solid-sites/ASES/blob/12d010eab53142550415a097fbe63cef17178ea4/docs/research/kernel-0/substrate-reduction/README.md) reports approximately 59 minutes, 22 studies and 23 Lean proof files. It demonstrates one productive source-grounded continuation and a physical-refinement stopping point, not a controlled comparison of inference allocation. Actual allowance consumed is unknown. The existing [fixed-structure proof](https://github.com/rock-solid-sites/ASES/blob/12d010eab53142550415a097fbe63cef17178ea4/docs/research/kernel-0/substrate-reduction/proofs/StaticTransitionGraph.lean) and [state arithmetic proof](https://github.com/rock-solid-sites/ASES/blob/12d010eab53142550415a097fbe63cef17178ea4/docs/research/kernel-0/substrate-reduction/proofs/BoundedState.lean) contain separable mathematical obligations, some decidable directly. They are useful qualification fixtures, not new research successes. Earlier native F3/F4/W5/W6 and P2 reviewer questions remain independently scoped. August Versus/Rust v1/v1.1 is superseded.

[Archive findings](ARCHIVE-FINDINGS.md) AD-001, 002, 003, 008, 009, 015, 017, 019: context sufficiency is task-relative; verification is obligation-limited; evidence is not authority; eliminate needless computations rather than merely optimize them; account for displaced costs. The current [handoff method](../../methodology/ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md#experiment-and-decision-admission) and [admission reference](../experiment-register/ADMISSION-MECHANISM.md) remain controlling. Reuse ASES-13 execution ledger, ASES-20 operation-to-route mapping, and WNPJNOTE-9 controller design. ASES-13/20 are not mechanically complete. No duplicate authority service or new resource solver.

The frontier agent owns scientific decisions and disputed abstractions, not host selection, funding, account bindings, queue maintenance, routine proof debugging or transcript interpretation. An independently exploring agent should receive a stable source-grounded baseline without the coordinator's preferred conclusion or other agents' premature findings. Task-relevant input is allowed; interactive steering must be tracked as a distinct condition. Offload does not grant workers authority to redefine the research problem.

## 2. Minimum useful task view

Expose logical capabilities, not necessarily separate tools. Use existing local tools where sufficient, direct deterministic calls where cheap, a shared submit/collect lifecycle only for work that needs it. Keep discovery and proof assurance separate from admission and execution.

| Operation | Minimum input | Minimum useful output | Default disposition |
| --- | --- | --- | --- |
| Evidence lookup | Question, scope, source cutoff | Matching claim, applicability, source pin, contrary evidence, uncovered interval | Read-only existing index/repository/CodeGraph |
| Compute | Formula or bounded deterministic procedure, inputs | Result, computation/version, assumptions and limits | Local deterministic CLI or isolated executor |
| Find counterexample | Model/property, input bounds, search constraints | Witness and replay or exhaustive bounded result, otherwise unknown | Z3/cvc5, enumeration, finite search |
| Formalize | Natural mathematical claim, permitted abstractions and premises, observables | Proposed exact Lean definitions/statement plus correspondence concerns | Bounded worker if needed; originating researcher accepts statement before proving |
| Prove | Frozen formal challenge, named declarations, imports/axiom policy | Proof-only delta, check receipt or remaining goal | Bounded tactic search first, then preauthorized worker |
| Check | Exact source and challenge revision, toolchain, target and policy | Build/check diagnostics, actual declaration and dependency/axiom result | Deterministic verifier; no model |
| Prepare experiment | Parent question, outcomes, cheapest discriminator, fixed assumptions | Candidate fixture, controls, instrumentation, plan and missing assumptions | Bounded worker, no empirical execution implied |
| Execute experiment | Exact admitted plan/candidate/envelope and authorization | Matched measurements, outcomes, controls, evidence and stop status | Existing execution adapter only |
| Challenge | Frozen claim/decision, relevant independent evidence | Independent criticism and falsifier | Preauthorized distinct-family reviewer, no peer exposure |
| Collect/status/cancel | Known request handle(s) | Compact status/result pointers, verified cancellation or unresolved state | Existing controller; no model polling worker |

Never turn the above into a mandatory multi-stage pipeline. A direct calculation can answer the question without any model, proof artifact, remote job or new review. A request already answered by an applicable theorem may be REUSE. A new statement need not entail a fresh empirical experiment; mathematical proof checking is not permission to run unrelated code.

### Task context and tool selection

Start the next frontier session with a short operation card, established research facts and exclusions, pinned source pointers, available capabilities and actual authorized budget. Do not dump all adapter manuals or full worker outputs into context. A controller resolves provider/host from an approved binding/profile; the researcher does not choose an alternative or diagnose secrets. Give the researcher only a compact capability status: available, pending qualification, blocked, with reasons. Actual capabilities must be established before exposing them as executable. Native shell is still valuable for local tools; a remote MCP is optional.

### Researcher request example (illustrative, not an executable API)

    operation: prove
    obligation: preserve unique selection during a local transfer
    source: rock-solid-sites/ASES@12d010eab53142550415a097fbe63cef17178ea4
    challenge: pinned StaticTransitionGraph.lean definitions and
               transferMaintainsSingleSelection declaration type
    constraints: unchanged definitions, statement and hypotheses;
                 Std only; explicit allowed-axiom policy
    outcome: proof-only patch and named declaration verification
    stop: checked result or bounded search exhausted
    destination: existing research proof/evidence location
    profile: operator-approved proof profile (not a provider name)

The controller resolves and records exact request bytes/hash, immutable source/dependency identities, confidentiality, authenticated caller, authorization revision, actual selected route, permitted execution envelope and idempotency identity. These are obligations on the existing controller, not fields the frontier model must invent. The example reuses an established theorem; run it as a qualification/replay fixture only if authorized, never claim it is novel discovery.

A genuinely unresolved experiment request should instead specify an observation and competing outcomes. For example, in Local-phase-discriminator.md (12d010e), ask a worker to draft the smallest candidate digital timing model and fixture distinguishing detector completion from actual destination completion, with whole positive and explicit denial controls. Preparation may return a plan and code for inspection; running a new candidate matrix requires admission, exact candidate identity and resource authorization. Do not add a blanket execution waiver because the researcher is unattended.

## 3. Evidence and scientific meaning

There are three independently qualified products: (a) the original mathematical or experimental question and its abstraction, (b) a formal proof or observation within that abstraction, (c) correspondence to the intended subject. A kernel-accepted proof only establishes (b) under its actual premises. A new stronger premise, changed definition, narrowed observation, smaller bound, changed statement or weakened control is a new candidate, not success on the old task.

For proof work, freeze a trusted challenge (definitions, imports, universe/context, named declaration types, allowed axioms). A worker may propose a changed challenge separately with reason. For the ordinary prove path allow only the designated proof delta; validate exact challenge and relevant dependencies against the immutable reference before checking. Reject unapproved dependency/import changes, extra assumptions, sorry/admit or unexpected axioms. Do not rely on source grep or exit zero alone. On 4.19.0 retain the current pinned compiler and inspect actual named declarations and their transitive axioms. A trusted statement-preservation check and separate kernel verification path must be qualified rather than inferred from compilation. For a newer toolchain consider native [Lake comparator and check](https://lean-lang.org/doc/reference/latest/ValidatingProofs/) (introduced in [4.35.0](https://lean-lang.org/doc/reference/latest/releases/v4.35.0/)); do not silently upgrade the source baseline. For both versions record the actual verified theorem types, target names, proof revision, import/toolchain identity, policy and checker version. A standard axiom is not necessarily allowed by every claim. Treat native computation trust and externally supplied precompiled artifacts as explicit dependencies. Separate proof worker and checker permissions: generated Lean and tactics can execute code, so no secret or publish privilege in the checking sandbox.

For counterexample search, keep model scope/bounds and solver outcome explicit: SAT witness must independently replay in the reference model; UNSAT is only a statement about encoded assumptions, and unknown/timeout is not absence. For proof-checking and test runs include observable target markers, actual command exit and negative controls; a successful process/provider status alone is not evidence. Preserve failed and partial artifacts.

### Minimal result view

Return only the scientific delta and a stable receipt pointer to full evidence. Distinguish execution state from semantic outcome and acceptance. Example of a deliberately fictional result (no execution implied):

    request: <existing immutable request identity>
    state: settled
    outcome: proof_checked
    obligation: transferMaintainsSingleSelection
    claim: unchanged named theorem against pinned challenge
    scope: mathematical selection model; no physical timing claim
    evidence: <verified proof/check receipt reference>
    resource: <actual counters or explicit unknown>
    next: none

Other scientific outcomes: applicable evidence reused; verified counterexample; bounded exhaustive absence; proposed statement/fixture awaiting acceptance; proof goal remaining; inconclusive; failed control; correspondence unresolved. Separate these from queued, running, rejected, transport-unknown, cancel-pending and terminal-unverified execution states. A checked proof is not automatic architecture adoption. Return concise diagnostics on routine failures, full transcripts only by request or for audit. Never accept unrelated prose or a preamble as a result.

## 4. Execution and cost containment

Separate cheap deterministic fast path from reasoning jobs. First reuse proof/evidence where exact relevant premises and observation policy remain applicable. Then attempt existing tactics, exhaustive enumeration or solvers under caps. Only delegate when there is useful remaining work. Select lower-cost OpenCode Go/Phoenix Grove routes through preauthorized profiles, not through model self-routing; verify model ID, actual allowance, account, no overflow and effective reasoning settings. Do not assume a free route is capable, zero actual usage or always available. A full GLM route may be suitable for formalization that cheaper models cannot complete but must be explicitly selected/authorized. Proof repair and ordinary harness debugging should remain with the worker within its fixed task and cap. Ask the frontier researcher only for a substantive ambiguity, counterexample, new assumption or actual decision.

The controller should return a handle quickly for independent longer jobs; the frontier can continue a distinct deduction, and retrieve a batch of completed results at a meaningful boundary. No expensive polling or waiting loop. Do not claim parallel inference/compute is available until tested. For dependent work, suspend that question or switch to a disjoint question rather than consume inference describing progress. Cap outstanding jobs, aggregate usage, and expiry. Keep the original research checkpoint and unfinished handles recoverable. On frontier session loss, a controller must either cancel scoped jobs or finish only already-authorized work within its expiry; do not silently renew authority.

Reuse the [existing admission process](../experiment-register/ADMISSION-MECHANISM.md), Work Notes coordination and existing dispatch ledger. Idempotent same request identity -> same existing receipt; same identity with different payload -> conflict. Record intent before remote call. Unknown receipt -> reconcile, not resubmit. Separate attempt identity from request identity; authorize bounded transport retry only when safe, not alternative answers to a substantive rejection. Terminal provider status and lease expiry do not prove process quiescence; a prior real cancellation probe contradicted that claim. Require independent quiescence or enforceable isolation before conflicting effects/reassignment. Unreconciled consumption retains its hold. Publication uses existing verified Git main/checkpoint policy, not worker direct writes to authoritative files. Controller verifies artifact hashes and result content before promotion; no deletion before verified custody.

## 5. Physical route selection before implementation

| Route | Evidence | Proposed use |
| --- | --- | --- |
| Sol cloud local CLI | 4.19.0 and proof suite reported at 12d010e; earlier Z3/cvc5 | Immediate deterministic tools in researcher workspace |
| Existing Git/Work Notes | Source-pinned publication demonstrated; current coordination APIs expose messages/claims/heartbeat | Candidate durable request/result exchange, not authorization or a process launcher |
| TierHive supervised CLIs | P2 read-only Phoenix Grove runs on VPS completed; failures and recovery retained in WNASES-43 | Preferred bounded offload host after actual researcher-to-controller credential/transport qualification |
| Existing CI | ASES-10 reviewer recipe and prior CI recovery/cancel evidence; allowance and credential constraints | Fallback or deterministic independent replay only on approved account; no implicit quota transfer |
| Modal/Codespaces | Existing credits/availability reports, not verified research-worker dispatch | Optional larger sandbox after resource/route qualification |
| AXLE, Lean LSP MCP, Kimina | Existing external tools, not qualified against exact ASES workload | Deferred optional optimization; ASES-30 public integration is separate |

Do not deploy a new server to provide an interface that a short CLI adapter or current controller can supply. First qualify whether the actual Sol/Astra environment can access the existing authorized Work Notes/Git request path and retrieve results; remote secure MCP/HTTP tunnel is another candidate if direct low-friction access needs it. API/SDK support does not establish access from the operator's subscription Codex cloud session. No arbitrary shell endpoint to orchestration host. No credentials in request/response or frontier environment; scoped controller only. Headless Access service auth and vault-backed account binding/custody must be verified, not inferred from desktop authentication. Avoid modifying existing auth or exposing the VPS publicly. Worker sandbox read-only base, isolated writable scratch, bounded CPU/RAM/wall time/bytes, restricted egress; immutable outputs verified in an independent checker. Use actual existing launcher ownership (WNPJNOTE-9, ASES-13/20); private operational records stay within authorized private stores. Public research repo contains only appropriate sanitized technical artifacts.

## 6. Before the next expensive run

A small end-to-end qualification is more useful than launching another frontier research session to discover the interface is unavailable. Proposed acceptance sequence; each step requires applicable scope/authority. Not yet an admitted experiment.

1. Inventory actual researcher-visible operations and versions, available Lean/solver binaries, source access, approved profile, quota, host capacity and authorized identity. Identify which actions can be local, avoiding remote setup. Capture capability card.
2. No-inference route probe from the actual intended frontier environment: submit a harmless echo/check intent, get a stable handle, re-read result across separate invocation; duplicate replay and wrong input/hash reject, test inaccessible route and bounded expiry. No model or untrusted code.
3. Pinned deterministic replay of known Std proof from 12d010e: correct positive result, altered theorem (even if valid), extra axiom/sorry, target absent, timeout and false-positive success markers. Validate that receipt really corresponds to original theorem. Separate challenge and solution, verify exact versions. Scope this as verification/qualification, not new research.
4. One bounded cheaper-worker proof task against a frozen challenge, with actual independent checker and no access to publish credentials. Preserve complete and incomplete results. Preselect actual approved model and route; choose budget through existing controls. No broad model evaluation.
5. One preparation-only request for the existing local-phase discriminator, with testable controls and no empirical launch. Check that changing the decision/fixture cannot create execution authority. Existing admission remains intact.
6. One recovery case: duplicate intent, interrupted requester, already running/unknown attempt, verified isolation or quiescence and final readback. No additional model needed for lifecycle qualification.
7. Only then choose next frontier assignment and load capability card. If offload fails, retain working local deterministic tools, exclude nonworking capabilities and do not burn expensive reasoning on integration debugging.

A researcher can continue with the currently qualified subset. However, the planned next high-cost session should not be sold as an offload experiment unless at least one useful worker operation is verified end-to-end from the real frontier environment.

## 7. Measuring whether the interface helps

Hold research question, source cutoff, admissible assumptions, independence, model and reasoning level fixed where possible; compare frontier-only against offload on matched or otherwise explicitly nonidentical tasks. Avoid post-hoc rediscovery of known answers as a novelty benchmark. Record frontier allowance/tokens (actual exposed meter only), worker model tokens and allowance separately, deterministic CPU/RAM/wall time, setup/retry overhead, waiting and operator interventions, accepted independent claim count/quality, falsifiers, assumption eliminations, completeness and semantic equivalence. Count invalid/duplicated findings and unresolved proof goals; include coordination/transport/verification costs. Stop evaluating when enough evidence exists for the parent allocation decision. Higher reasoning level and unattended duration are distinct variables; no claim that higher is better until evaluated. The most useful result is reduced expensive inference per accepted novel finding without weaker assurance, not volume of proofs or tool calls. 

## 8. Current disposition

Draft, not ready to dispatch. Design has not been independently reviewed or exercised. Unknowns: exact cloud-to-controller route and caller auth, authoritative current quota and worker profiles, isolated checker/version and statement comparator for 4.19, appropriate durable request/receipt access boundary, actual host headroom and aggregate budget. Resolve these in existing controller/proof qualification work before selecting any build. If a thin adapter is needed, compile a bounded implementation packet only after the interface and deployment prerequisites are settled. No new global ontology, persistent service, model invocation, experiment, provider charge or public plugin is implied.


## 9. Implementation effort tiers (2026-11-29)

Operator asks to maximize existing tools first. Distinguish demonstrated components from actual availability in the intended frontier session.

| Tier | Capability | Change and qualification |
| --- | --- | --- |
| 0 — existing tools/procedure | Pinned local Lean/Std proof verification and tactics, Z3/cvc5, local deterministic scripts, bounded enumeration | Prior research used these; inventory exact versions in next session. Keep computation local where possible, use existing proofs and reference commands. No new integration. |
| 0 | Repository/knowledge retrieval | Use exact Git reads, existing research index and local experimental Knowledge Index CLI; CodeGraph existing owner-authenticated public issue/Actions/B2 route when CI allowance and access permit. No assumption Codex cloud can author issues as required; no private material in public issues. |
| 0 | External workers with manual controller | Existing OpenCode/Codex CLI and reviewer workflow; prepare frozen proof or harness obligations through Git/Work Notes, authorized controller executes and returns durable receipt. Prior reviewer success is not proof-worker qualification. No unattended launch from arbitrary note. |
| 0 | Research-session preparation | Supply a curated baseline, known proof source and reusable check commands, explicit operation budget and stop rules. Separate deterministic output and inference. |
| 1 — small changes | Standard invocation recipes | Short existing-tool shell/CLI recipes for pinned Lean targets, bounded solvers, capture of diagnostics, resource limits and stable evidence references. Reuse rather than wrap every native command. |
| 1 | Worker handoff convention | One small source-pinned request/receipt convention in existing Git/Work Notes, initially supervised by the existing controller. Compact accepted result vs remaining obligation. No service or new ledger; no automatic execution authority. |
| 1 | Existing-tool configuration | Install pinned Lean/solvers on an isolated approved worker if absent; VPS inventory 2026-11-28 does not list Lean or SMT solvers. Optional upstream LSP tool for proof authors, not prerequisite. |
| 1 conditional | Direct researcher-to-controller communication | Try already authorized Git/Work Notes or existing tunnel/CLI path, harmless request/result round trip first. If actual client auth and controller already suffice, thin adapter only. If headless credential, launch authority or supervision missing, this moves to tier 2. |
| 2 — substantial | Fully unattended dispatch and recovery | Finish existing ASES-13/WNPJNOTE-9 controller integration, authenticated scope, reservation, idempotency, actual termination/isolation, uncertain receipts and expiry. Not a second queue/ledger. |
| 2 | Independent statement-preserving verification at scale | Qualify exact challenge comparison, axiom/dependency policy, executable code isolation and receipt integrity. Existing Lake/newer toolchain or upstream checker before custom development. Manual constrained checking can begin in tier 0/1; don't claim it provides a general secure service. |
| 2 | Multi-host capacity and scheduling | Modal/Codespaces/CI route qualification, aggregate metering, permissions, resource reservation, cancellation and custody. Defer until needed. |
| 2 deferred | Public Lean plugin, new hosted service | ASES-30; upstream-first, separate distribution/security/hosting decision. |

Minimum next-run configuration: curated source context and existing local deterministic tools; a bounded proof/harness handoff to an existing supervised worker if verified. A no-inference round trip through the actual frontier environment is the first integration discriminator. Do not block use of tier 0 on finishing general-purpose dispatch, but don't describe a manually mediated run as unattended offloading. For a truly unattended high-cost run, either qualify a narrow existing transport/authorized controller and result path, or restrict the run to available local tools and explicitly report no autonomous delegation. Current tier estimates describe engineering scope, not measured durations or costs. No new invocation, installation, experiment or tool build authorized by this classification.
