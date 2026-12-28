---
title: Execution Engine Vision
version: 2026-12-28.3
program: ASES
layer: Architecture
document_type: Architecture Vision
status: Active
authority: Canonical
canonical_repository: ases
depends_on:
  - docs/methodology/AI Orchestration Guide.md
  - docs/requirements/Methodology to Requirements Mapping Specification.md
  - docs/research/kernel-0/Kernel-0-Evidence-Packet.md
related_documents:
  - docs/historical/Engine Architecture and Experiment History.md
  - docs/architecture/Task-Scoped Information Architecture Decision 2026-11-21.md
last_updated: 2026-12-28
---

# Execution Engine Vision

## Purpose and current boundary

ASES defines how engineering should be performed; the execution engine supports and mechanically enforces the applicable requirements where justified. It is not a replacement for the human operator, model judgment, development tools, or the methodology itself. This document describes the intended responsibilities and boundaries, **not a deployed architecture or a frozen implementation design**.

The engine should coordinate durable work, enforce authority at the actual effect boundary, preserve verifiable evidence and allow continuation despite disposable executors. It should minimize unnecessary reasoning, repeated context, resource consumption and operator intervention. Human approval and engineering judgment remain outside the mechanical substrate.

## Established authority and continuity requirements

The goal of Kernel-0 is to construct the smallest object that can constrain computation while preserving the guarantees ASES requires. A candidate must allow the intended computation and exclude forbidden effects even when the computation is untrusted. To justify a proposed element, identify the guarantee that would fail without it and check whether the remaining elements can supply that guarantee.

**ASES requires Work Units to isolate models and their work.** This requirement guides the design of Kernel-0. A candidate must support that isolation. Other uses of the kernel remain open.

### Kernel-0 and the source of authority

The design question is how little must be trusted to exclude unauthorized change. Start with authority. A computation can produce a perfectly correct result and still have no standing to commit it. The governed computation cannot supply its own permission, certify that a past grant is still live, or enlarge what it received. This applies equally to a model, a deterministic program and a restarted coordinator.

The higher authority determines the grant. Kernel-0 gives that decision effect at the point where a change would become authoritative. A lower action can exercise delegated power within its limits. It cannot make itself a source of power. A new governing grant supersedes the old one and invalidates every lower grant derived from it, even where the new scope looks identical. Any continuing permission must be grounded in the new grant.

### ORDER and internal time

The [review history](../research/kernel-0/ORDER-review.md) traces the two-primitive challenge, the competing proposals and the final build decision. See the [project decision guide](../DECISIONS.md) for adjacent questions.

In the ISOLATE, CONNECT and ORDER formulation, **ORDER** expresses internal time through constraints on which transitions can occur before or after others. If a request starts under a live grant, withdrawal before commitment and withdrawal after commitment must be distinguishable. Otherwise the system cannot both exclude the stale request and preserve an earlier valid commitment.

This guarantee requires coherent ordering of the affected events. Independent events can remain unordered. A periodic tick, a global clock and a particular representation of history are optional implementation choices. A guarantee expressed in elapsed seconds would additionally require trustworthy information about elapsed time.

Revocation is immediate in the order of the affected decisions. A pending request loses the ability to commit under the withdrawn grant. An effect already committed remains part of history, even if its receipt arrives later. Physical cancellation, remote delivery and recovery of lost evidence each need an explicit contract. The [Kernel-0 Evidence Packet](../research/kernel-0/Kernel-0-Evidence-Packet.md) sets out these requirements without choosing a processor, clock, compiler, scheduler or storage scheme.

### Work Unit and conditional relationships

A **Work Unit** is a durable, bounded identity for work. It can be empty, with no running computation, attached agent, allocated capacity or child. The boundary remains in force while the work is idle. A grant binds a relationship to that particular Work Unit. The Work Unit determines which authorized relationships are available to activity inside it. An attached tool, resource or executor cannot attach itself, keep a grant alive or govern the Work Unit by possessing a handle.

- A **resource** supports or limits activity. Allocation alone gives no callable interface. An **attachment** makes a particular interaction across the boundary available within its grant. Inbound access, outward effects and export each require the applicable authority.
- **Execution** describes activity inside the boundary. Where work needs a continuing executor-facing position (an **Attachment Point**), that position survives replacement. Its former occupant loses eligibility. The same process may return only under current authority. A Work Unit can have zero, one or several such positions.
- **Containment** imposes every applicable outer restriction. A child needs its own grant. Possession by a parent confers neither automatic inheritance by the child nor automatic management rights on code running in the parent.

For example, a coordinator may choose between two claims on the same CPU allowance only under delegated allocation authority. The choice of winner belongs to coordination. The protected change must respect the current grant and joint limit. Kernel-0 needs no concept of a CPU or scheduling algorithm.

### Recovery and disposition

Keep identity, provenance, containment, grants and lifecycle facts protected from edits by the work itself. An authentic record can still be obsolete. Restart establishes no authority. Reopen only on trustworthy evidence of the current governing state and outstanding effects. An equivalent current view can suffice without replaying every event. Where current authority cannot be established, no permission can be exercised and surviving work stays sealed.

Withdrawal of a grant, sealing of a boundary and destruction of the Work Unit are different events. Sealing preserves bounded contents while disabling activity. Destruction requires authorized transfer or disposal of all dependent durable contents, including children. Interruption must preserve confinement. Moving a sealed child to another parent cannot widen its authority. Every retained grant must fit the destination or be narrowed or withdrawn in the same authorized change.

### Interpretation and evidence

The [September component design, sections A–L](https://github.com/rock-solid-sites/ASES/blob/741abfb905a270a90cab62213cf74fcda257b223/docs/architecture/EDASES%20Work%20Unit%20Component%20Design.md) superseded the earlier mandatory three-level hierarchy. References to a Work Unit, Attachment Point and Execution together describe a continuity requirement where that configuration applies. The [foundational reduction](https://github.com/rock-solid-sites/ASES/blob/741abfb905a270a90cab62213cf74fcda257b223/docs/research/work-unit-0/Work-Unit-0-Foundational-Reduction.md) shows how the selected Work Unit policy can be expressed using existing Kernel-0 semantics. This establishes neither mathematical necessity nor uniqueness of the Work Unit. The [December reconstruction](../research/kernel-0/Kernel-Work-Unit-Reconstruction.md) examines a particular model with replaceable positions. Neither construction fixes Kernel-0's vocabulary.

Keep semantic judgment, orchestration, resource management, observation and role profiles above the substrate. Identify every trusted dependency needed for the claimed guarantee. Check the adequacy of the abstract model separately from the behavior of any implementation. Neither a successful run nor a proof about one model establishes that a deployed path enforces its assumptions.

## Agents and Consoles above the substrate

The [Agent/Role/Model/Console methodology](../methodology/AI%20Orchestration%20Guide.md#agents-roles-models-and-consoles) distinguishes continuing functional participants from replaceable reasoning engines and executions. Agent continuity is a higher-level responsibility, not a replacement for the guarantees for work and any continuing positions. A Console is a role-facing interface to existing information, instruments, evidence, coordination and recovery capabilities. Strategy and researchers/builders retain scientific and engineering judgment; Orchestration controls authorized execution and resource coordination. A Research Console is one specialization; existing Researcher Harness mechanisms are experimental and independently qualify only their tested slices.

Do not infer new Kernel primitives, a resident agent process, provider-specific session identity, a unified service, automatic failover or a fixed UI from these requirements. Distinguish accepted authority and work state from replaceable model/context representations, controller observations and Console views. Model or Console replacement must not silently confer authority, lose required recoverable work, repeat unknown effects or defeat independence/provenance. The actual capability-compatible and authorized route remains a separate execution decision.

## Responsibilities above the substrate

| Responsibility | Intended boundary |
| --- | --- |
| Execution coordination | Thin, replaceable execution API; bounded dispatch and observable outcomes, durable continuation and explicit cancellation/stop authority. No blind duplicate launch when outcomes are unknown. Model harnesses and providers remain replaceable. |
| Resource planning and admission | Advisory planning is distinct from authoritative admission and bounded resource reservation, launch, observation and settlement. The [Resource Solver reconciliation](../research/Resource%20Solver%20Specification%20Reconciliation%202026-11-02.md) records the experimental subsystem design; it is not the Kernel or a deployed control plane. |
| Methodology and assurance | Apply the relevant workflow and verification criteria rather than a universal pipeline. Mechanically enforce authorized gates only where the governing rule and effect boundary are established. Support independent review and human acceptance without transferring judgment to the Kernel. |
| Role-facing Consoles | Compose role-appropriate views and qualified capabilities over existing boundaries; support research and other work without duplicating the controller or transferring judgment or authority to a Console. |
| Context and evidence | Select task-relevant current information; preserve decisions, reasoning, rejected alternatives and source-bound evidence at their existing durable homes. Follow the [accepted task-scoped architecture](Task-Scoped%20Information%20Architecture%20Decision%202026-11-21.md); no mandatory graph, resolver, service or session ritual. |
| Human planning and visibility | Expose meaningful status, dependencies, uncertainty and interventions. Git retains technical artifacts; Work Notes retains operational position; Projektor retains planning and adoption decisions. Do not assume a new global state database or UI must replace them. |

Recoverability means recovering authoritative state and the actual disposition of effects, not guessing that a process completed, that an unseen response meant no effect, or that a recorded job is the continuing Work Unit. Separate launch intent, observed execution, effect acceptance, publication, observation and finalization where their distinction matters.

## Current implementation and assurance position

The November research examined native authority/ownership and local Rust execution/custody experiments on separate experimental PR stacks. They demonstrate specific bounded mechanisms and counterexamples, not an integrated Kernel, production launcher, universal security boundary or completed Work Unit model. The [engine architecture and experiment history](../historical/Engine%20Architecture%20and%20Experiment%20History.md) records source-pinned reports, earlier alternatives and current work pointers.

The handoffs in [experimental PR #77](https://github.com/rock-solid-sites/ASES/pull/77) address a confirmed native pending-effect admission defect and Work Unit adequacy against the Rust prototype. They are preparation, not evidence of a repaired implementation or newly passing tests. In particular, native replacement of an execution at the same continuing position within a Work Unit, with atomic exclusion of the old authority, is a discriminating adequacy question. Neither a durable job ID nor a process exit check is sufficient. The [December research index](../research/kernel-0/README.md) distinguishes later bounded results from independent acceptance.

Human integration planning is ASES-8; current technical continuation is WNASES-4, with dependency inventory and independent replay tracked separately. Consult current work records and pinned source before dispatching. Do not merge experimental components or revive the retired Crosslink/VPS setup on the strength of this vision.

## Rationale and history

The original architecture vision emphasized traceable reasoning, recoverable state and mechanical enforcement. Earlier state-gated engine proposals and technology surveys explored many concrete mechanisms; adversarial reviews challenged prematurely selected stacks, insufficient falsifiers and overlapping lifecycle ownership. The present boundaries retain the useful goals while refusing to elevate implementation convenience or historical labels into authoritative semantics.

See [Engine Architecture and Experiment History](../historical/Engine%20Architecture%20and%20Experiment%20History.md) for the original vision, proposal, reviews, UI/system surveys, neutral derivation packet and November evidence. The [methodology-to-requirements mapping](../requirements/Methodology%20to%20Requirements%20Mapping%20Specification.md) defines the higher-level requirement boundary. Revise implementation requirements through evidence and explicit decisions, not silent promotion of an experiment.
