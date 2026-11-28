---
title: What must a rejection witness say about concurrent repair?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Can-a-rejected-retry-settle-an-old-effect.md
  - docs/research/kernel-0/Selecting-discriminating-verification.md
  - docs/research/kernel-0/State-elimination-under-partial-contracts.md
last_updated: 2026-11-29
---

# What must a rejection witness say about concurrent repair?

A refusal can leave the proposed external effect unchanged while concurrent maintenance changes an owner record. Seeing those two facts does not tell a verifier whether the change was caused by the rejected request. A request-wide no-effect promise needs a precise attribution boundary. A promise about observable replies alone can use a weaker state projection. [Native source discriminator](Can-a-rejected-retry-settle-an-old-effect.md)

## Two traces with the same authoritative snapshots and reply

Fix a Work Unit with an older published effect and an owner record that still says pending. Suppose the selected consumer contract permits an independent authorized maintainer to settle that effect. It prohibits a rejected request from itself initiating any mutation to the selected owner record.

- In one history an authorized maintenance decision settles the old effect. A conflicting submission receives a refusal and has no authoritative effect of its own.
- In the other history the rejected submission is what initiates the settlement. The same old effect settles and the same refusal is returned.

The same snapshots, refusal, older accepted receipt and total order of the visible events can occur in both histories. The contract accepts the first history and rejects the second. An observer that sees only the visible events cannot decide the origin-sensitive property exactly. More precise state diffs would still show only that the old pending entry changed. The [Lean fixture](proofs/AttributedRejection.lean) proves this projection counterexample and the corresponding two-case frame rule.

This is a distinction between a prior effect's valid authority and the authority that initiates a consequential reconciliation now. The old effect's proof justifies *which* facts a repair may rely on. The chosen contract still determines who may perform it and whether it may be attributed to the current operation. Naming a transition “maintenance” or signing a later log line cannot supply either fact.

## Scope at the actual transition

For a stronger conformance claim, a witness can bind the actual owner transition to the caller/request or to an independent authorized decision. State the declared protected footprint and which changes a negative outcome permits, if any. Verify each selected mutation against the permission for its real origin. Unrelated state writes, scoped diagnostic events and an independently ordered repair can be outside that footprint without misleading the caller. Where maintenance starts in response to an input, the specification must say whether that trigger is permissible even when the input's main operation is rejected. Ordinary causal dependence and delegated authority need not have the same boundary.

A paired control can help qualify any future test. It holds the old effect and maintenance inputs fixed and varies whether a rejected request occurred, while recording actual origin at the protected owner cut. A result comparing only global before/after state would conflate an independent simultaneous step with a request effect. A change in timing alone also proves no useful provenance. Future native execution needs the selected contract and its own admission.

## When a weaker state projection is enough

If the promise concerns only future consumer observations, a hidden administrative change can be treated as a stutter when its before and after states have the same permitted continuation behavior. Equality of one immediate projection is insufficient. In the native shape, a pending flag can be hidden from the caller at one cut but change the next protected admission or disposition. That continuation distinguishes the states unless a separate contract makes the prospective difference unobservable.

For a deterministic total consumer interface, continuation equivalence gives an exact state-only criterion: if all future calls see identical protected observations from the two states, the step is invisible to that interface. If some suffix differs, it supplies a counterexample. A partial interface additionally needs evidence that the compared suffixes are genuine permitted inputs. This criterion speaks only to the observation promise. It leaves origin-sensitive authorization and actual external effects as separate proof obligations. [Interface-relative state reduction](State-elimination-under-partial-contracts.md)

**Disposition.** Reuse the older conflict evidence only for the F4 footprint it checked. To qualify a request-wide negative in the native composition, choose an attributable-change contract and bind both the protected owner transition and its origin. The Lean 4.19.0 proof checks the abstract impossibility; no runtime trace or new trial was used.
