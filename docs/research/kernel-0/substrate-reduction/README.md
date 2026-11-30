---
title: Kernel-0 foundational substrate reduction
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Index
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Kernel-0-Evidence-Packet.md
  - docs/research/historical-idea-recovery/RESEARCH-QUESTIONS.md
last_updated: 2026-11-30
---

# Kernel-0 foundational substrate reduction

Research into eliminating computation, authoritative information and physical assumptions below the provisional Kernel-0 semantics. The current Evidence Packet and Engine Vision govern adequacy. The pinned direct RTL and protected ingress results are bounded realization evidence. [Engine Architecture and Experiment History](../../../historical/Engine%20Architecture%20and%20Experiment%20History.md) records the supersession of the August Versus/Rust architecture.

[Combined bounded realization and residual assumptions](Combined-event-level-realization.md) gives the synthesis and the physical verification frontier. The [proposed local-phase discriminator](Local-phase-discriminator.md) records the bounded comparison awaiting admission. The [destination-acknowledged pair holder](Destination-acknowledged-pair-holder.md) narrows it to destination settlement and reuse of untagged completion paths under explicit event assumptions.

- [What does synchronous timing supply to Kernel-0?](Timing-obligations.md) derives contract-relative capture and publication conditions and an exact replay criterion for prescribed local event orders.
- [Which timing obligations can a local event boundary carry?](Event-driven-boundary.md) constructs clockless event-level refinement under a local completion and exclusion contract.
- [When can publication leave readers running?](Publication-without-pausing-readers.md) gives a pinless immutable-selection construction and a sharp tag bound for mutable snapshots.
- [Which bounded transition checks can be removed?](Specializing-the-transition-law.md) replaces generic invariant evaluation with exact operation-local residual conditions and an inductive invariant.
- [What information must the bounded Kernel-0 holder retain?](Retained-information-in-the-bounded-model.md) derives exact reachable state counts and tight 14-, 13- and 11-bit representation bounds for the complete current view.
- [How much state can a reply-only interface forget?](Reply-only-information.md) derives the exact future-observation quotient for a strictly narrower interface and identifies when future grantability keeps work values live.
- [When can withdrawal avoid rewriting descendant state?](Withdrawal-without-descendant-writes.md) gives the exact lazy attenuation criterion and the history cost of granting a parent its old mask back.
- [How much framing does a protected offer need?](Self-delimiting-offers.md) specializes delay-insensitive coding to the bounded catalog and separates structural completeness from malformed-stream rejection.
- [When do overlapping local orders guarantee one coherent history?](Ordering-overlapping-supports.md) gives an exact support criterion and lifts it from static event types to repeated occurrences.
- [What can replace a retired-lane record?](Irreversible-issuance.md) derives the exact spent-set bound at the grant interface and the reduction under fixed issuance order.
- [Can replacement leave the rights mask where it is?](Replacement-without-moving-rights.md) derives a position-owned mask representation that eliminates mask movement and dependent updates at replacement.
- [How many observations must remain trustworthy at the effect?](Fault-tolerant-authority-observation.md) derives exact faulty-observation separation and distinguishes safety from fault-tolerant success.
- [When can several resolved effects share one physical update?](When-physical-effects-can-merge.md) separates transition commutation from safe merging and gives an exact guard-stability requirement.
- [What distinguishes consecutive clockless offers?](Repeated-offers-without-a-clock.md) derives causal hold and reset conditions, including a per-wire-ordered mixed-symbol failure and stopped-source controls.
- [When can fixed logic evaluate an offer as its fields arrive?](Monotone-fixed-evaluation.md) gives a monotone finite compilation and a concrete internal reset counterexample.
- [Which internal reset observations can be omitted?](Selective-reset-evidence.md) gives an exact hazard criterion for clearing only the stale internal signals that can enable a wrong result.
- [Can state encoding itself rule out a torn publication?](State-encoding-without-an-atomic-write.md) proves the exact one-install code property, endpoint timing and the multi-install read obstruction.
- [When can the authoritative holder use only irreversible storage?](Irreversible-versus-reusable-storage.md) characterizes finite write-once state and shows why arbitrary bounded-law flip histories require a reusable distinction.
- [How much trusted information binds outsourced content?](Binding-content-outside-the-holder.md) identifies what an untrusted proof cannot replace and when protected structure shrinks the required trusted labels.
- [When can conflicting lanes act without shared evidence?](When-conflicts-need-shared-evidence.md) derives an exact no-coordination obstruction without requiring success under contention.
- [When can an earlier decision survive until the effect?](Stable-decisions-without-revalidation.md) gives the maximal region for exact reuse of a reply and relative operation, including permanently missing rights.
- [Can fixed structure realize the entire finite transition law?](Fixed-transition-structure.md) gives an exact static-route construction and scopes scaling without general programmability.

## Physical refinement continuation

The [composed NAND candidate](NAND-pair-holder-control-contract.md) specifies the restricted independent-profile pair law, actual endpoint events and one protected read/write handoff. The next unadmitted decision is the [NAND Y leaf discriminator](NAND-Y-discriminator-plan.md). It separates receiving feedback, presentation at the protected read input, and retirement at the consequential acknowledgment join. Move to a whole-pair test only after the leaf path and its instrumentation can answer the scoped question.

| Question | Conditional result and limit |
| --- | --- |
| Can the Y command release without a fixed guard time? | [Explicit NAND feedback](Feedback-qualified-Y-storage.md) supplies a causal retaining cut in a stable-gate model. [Receiver-pin sensing](Receiver-pin-sense-for-Y.md) replaces branch delay bounds with actual voltage, loading, phase and stability obligations. [Relative timing](Pair-holder-relative-timing.md) and the [direct-control timer](Timed-direct-control-Y-candidate.md) offer bounded alternatives, including a startup collision requiring qualification. |
| Can the ACK reset and target-data wire go away? | [Changed binary cells](Transition-acknowledged-changed-cells.md) use local value transitions and terminal receipts in the ordered-channel model. A global toggle can alias across an omitted write. The [four-phase join analysis](Pair-holder-completion-join.md) isolates the state or equivalent qualification needed when one output indicates both directions. |
| Can observation and retirement proceed separately? | [Protected port retirement](Protected-pair-port-retirement.md) distinguishes spacer from disabled generation. Routing only the selected enable removes the dormant fork check. A protected snapshot preserves a capture cut while later writes continue. [Read/write handoff](Protected-read-write-handoff.md) requires effective exclusion at sinks even with filtered arbiter grants. |
| Can Y be eliminated as a separate mutable destination? | [Immutable selection](Pair-publication-by-immutable-selection.md) gives a value-name alternative when a separate actuator or unguarded raw Y output is outside the contract. Actual selection, coherent observation and fresh attribution still need evidence. |
| What else defeats positive progress or recovery? | The [dependency criterion](Pair-holder-completion-dependencies.md) rejects completion cycles and requester-owned release. [Recovery evidence](Pair-holder-recovery-evidence.md) bounds the additional distinctions required by stronger reset and delayed-delivery promises. |

These are source-based deductions and candidate preparations. Consequential closure, actual isolation, component behavior and exact implementation correspondence remain open. Evidence for a clockless physical realization awaits selection and admission of a concrete fixture and controller.

WNASES-36 carries the operational position. Retained proofs and counterexamples live here. Arguments have the assumptions stated in each report. Physical trials have their own admission and evidence requirements.
