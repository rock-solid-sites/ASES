---
title: Where must native Work Unit replacement bind the execution?
version: 0.1.0
program: ASES
layer: Research
document_type: Source Analysis
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Native-acceptance-and-recovery-boundaries.md
  - docs/research/kernel-0/Independently-replaceable-work-unit-positions.md
  - docs/research/astra-followup-20261125/round25/WORK-UNIT-AUTHORITY-RUST-CUSTODY.md
last_updated: 2026-11-29
---

# Where must native Work Unit replacement bind the execution?

The pinned native manager constructs a current envelope for a worker write using the owner's selected state. That proves the manager can submit current work. It leaves the owner unable to authenticate which eligible execution initiated a fresh mutation. A stronger Work Unit replacement contract needs that information before the manager normalizes a request, and must keep the decision current at the true effect boundary. The historical two-worker probe never reached runtime. [W5/W6 requirements](https://github.com/rock-solid-sites/ASES/blob/38a61d2c28c68bb6bc43c3d0d42d2b76a575a50f/docs/research/astra-prelaunch-20261123/WORK-UNIT-ADEQUACY-TEST-PACKET.md) · [Two-worker preflight](https://github.com/rock-solid-sites/ASES/blob/7cb443821659ad7606b906ba601952afde028d66/docs/research/phase-ii-native-recovery-uid/TWO-WORKER-SEAM-REPORT.md)

## What can be reused

| Candidate boundary | Verified source fact | Open W5/W6 condition |
| --- | --- | --- |
| Rust resource-control | One-use launch intent, exact launch-bound exit evidence and conservative unknown custody. A different launch identity is blocked in the active phase of the pinned profile. | Durable work/position and selected execution binding are absent in this interface. Continue to use it for admission and custody evidence. |
| Fixed manager’s work forwarding | The call accepts the bounded write request shape and reconstructs the payload from a fresh owner snapshot. The current write always supplies F4 authority version 2 in the fixture. | The observed forwarded input lacks a trusted distinction between issuing workers given the same work input and owner state. The manager’s own privilege cannot stand in for the outgoing versus successor eligibility decision. |
| Flat managed effect gate and native owner guard | The F4 holder label changes when replacement advances a version. Fresh F4 eligibility uses the presented version and existing flags. F3 checks the supplied current content registration, native epoch and selector under the owner session through the append. | The protected append has useful ordering machinery. Neither the presented version nor the content registration binds the actual originating execution by itself. |

The first two-worker comparison was blocked before any worker request because its pinned UID-separated image was absent. A same-UID local alternative cannot establish the selected worker-custody claim. More importantly, a successful fixture with two named workers and distinct fresh request IDs would still lack W5/W6 unless the actual owner could authenticate their distinct execution eligibility and perform an owner-ordered supersession. [Rust and native source crosswalk](../astra-followup-20261125/round25/WORK-UNIT-AUTHORITY-RUST-CUSTODY.md) · [Manager normalization](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-ii-native-recovery-uid/fixture/owner_controller.py#L112-L124) · [Worker request dispatch](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-ii-native-recovery-uid/fixture/owner_controller.py#L178-L198) · [Actual append guard](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-ii-native-ownership/native_sink.py#L53-L134)

## Necessary distinction and a sufficient reference shape

Fix continuing W and P with an outgoing execution X and a successor Y. In two possible continuations after supersession, choose the same intent, new request identity and selected owner state. One request is from X and the other from Y. If every trustworthy input to the actual authorizer is the same, it must give the same outcome. This conflicts with fresh denial for X and fresh acceptance for Y. A sender-supplied proof of the current epoch or a freshly restamped content envelope supplies no distinction in those two histories. A trusted adapter can supply one if it authenticates the ingress identity *before* normalization and protects the binding through the effect cut.

A sufficient abstract shape is a protected relation from stable (W,P) to the current authenticated execution incarnation. Strictly scope the evidence to the position and tenure, keep it non-reusable under the declared failure model, and bind each fresh effect to the originating execution. Two possible physical realizations are a per-execution channel controlled by the selected owner and a trustworthy adapter whose admissions share or are fenced against the actual owner decision. Both must serialize the accepted effect against a replacement of the current binding. Validating a queued request only before replacement leaves an unguarded later effect. Actual restart must preserve or re-establish currentness before serving. The construction leaves open which owner should hold the relation and whether its implementation should use a capability, a channel or another authenticated binding.

For the reference history, a fresh X append ordered before replacement changes the accepted contents and stays visible afterward. If replacement comes first, a fresh X append is refused without a change and a fresh eligible Y append succeeds on the same position. Historical outcomes of prior X operations have their own observation authority. The [Lean proof](proofs/ReplacementIngress.lean) checks the indistinguishability result and both serial behaviors in a single-position state model. It uses authenticated input as a premise.

**Disposition.** W5/W6 remain **NOT REPRESENTED** in the pinned native and Rust paths. The next design choice is which real authority can bind an authenticated execution at ingress and make the replacement and effect decisions coherent. Verification can reuse the actual append and retained-evidence paths after this seam exists. Keep attempted host compatibility, authentication, authorization semantics and failure conformance as separate claims. No new native operation, fixture run or owner selection was made.
