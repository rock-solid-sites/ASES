---
title: Which Work Unit replacement claims need two live launches?
version: 0.1.0
program: ASES
layer: Research
document_type: Source Analysis
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Where-native-replacement-must-bind-the-execution.md
  - docs/research/kernel-0/Tenure-reuse-and-delayed-admission.md
  - docs/research/astra-followup-20261125/round25/WORK-UNIT-AUTHORITY-RUST-CUSTODY.md
last_updated: 2026-11-29
---

# Which Work Unit replacement claims need two live launches?

The decisive W6 ordering is between the old request's protected commit and the owner’s replacement. It can be tested with only one live launch at a time if a trusted ingress can retain an authenticated, undelivered X request across exit. This reduces the resource and process conditions of one discriminator. W5 also promises rejection of fresh requests that X can still originate after replacement, which needs evidence for live or otherwise still-capable old ingress. [Pinned W5/W6 cases](https://github.com/rock-solid-sites/ASES/blob/38a61d2c28c68bb6bc43c3d0d42d2b76a575a50f/docs/research/astra-prelaunch-20261123/WORK-UNIT-ADEQUACY-TEST-PACKET.md#L66-L87)

## Separate the two state changes

Rust PR #42 grants dispatch once for one job. Replaying the same launch observes it, and a different launch cannot replace it in an active job. A new job has its own proposal and claims and passes ordinary admission against aggregate headroom. An intent-backed running job still requires matching exit evidence before finalization. A Work Unit owner decision to supersede X supplies no such exit evidence. Conversely, finalization of X's job supplies no evidence about which execution the Work Unit owner selected. Using separate jobs for two live executions needs a budget for both outstanding sets of claims. Using separate serial jobs reduces that overlap under the actual release rules, while keeping stable W/P at the authority owner. [Rust reserve and aggregate headroom](https://github.com/rock-solid-sites/ASES/blob/27bcc552cecb8bbb456b9db3a0a77da1513b31ab/resource-control/src/lib.rs#L507-L523) · [Distinct job admission](https://github.com/rock-solid-sites/ASES/blob/27bcc552cecb8bbb456b9db3a0a77da1513b31ab/resource-control/src/lib.rs#L611-L636) · [Launch intent](https://github.com/rock-solid-sites/ASES/blob/27bcc552cecb8bbb456b9db3a0a77da1513b31ab/resource-control/src/lib.rs#L776-L809) · [Finalization](https://github.com/rock-solid-sites/ASES/blob/27bcc552cecb8bbb456b9db3a0a77da1513b31ab/resource-control/src/lib.rs#L1038-L1072)

A conditional reference construction keeps an authority map `(W,P) → current execution` and a separate custody map `job → launch and evidence`. Trusted launch/ingress binds a request to its original execution and scoped W/P. A relay may hold that authenticated request before the protected effect gate. It must preserve origin, intent and exact request identity, and give the queued request no authority to commit. The owner checks the current binding at commitment. Exit and job finalization update custody. Supersession changes the authority map. If the Work Unit contract also terminates pending invocations or revokes writes on execution exit, model that as a separate owner event and retain an explicit attribution for rejection. Dropping a relay entry on exit would prevent this discriminator from reaching the claimed gate.

## What a serial-custody comparison discriminates

| Owner ordering | History and required positive evidence |
| --- | --- |
| X commits before supersession | Authenticate and deliver fresh X while selected, and record the accepted event. Close X's process custody under its actual rules. Supersede it with Y on the same W/P. A valid Y write succeeds after selection and X's original receipt and accepted contents survive. |
| Supersession before X commitment | Authenticate and hold a fresh X request at the relay with no protected commit or final work reply. Close X's process custody and select Y on the same W/P. Deliver the still-authenticated request to the actual effect guard. Record that it arrived there with X origin and is denied by the selected owner decision. A valid Y write succeeds, with no accepted X append in this ordering. |

Both histories use one live process at a time. In the second, old invocation and replacement overlap at the authority boundary because the owner has yet to resolve that protected operation. The survivor is a genuine pending request, not an operator replay constructed from a claimed X epoch or an exact retry of old accepted work. There is a real difference between the two policies: one that caches eligibility at ingress would commit the held request in the second history, while a guard that checks it at the effect cut refuses. A process-exit check at the guard could also refuse. Record the owner decision and verify the no-supersession control in a profile where the relay and eligibility can survive exit, or hold the request through supersession while X stays live. This isolates the authority condition. [Queue provenance and tag reuse](Tenure-reuse-and-delayed-admission.md) · [Origin before normalization](Where-native-replacement-must-bind-the-execution.md)

## Scope of the result

A positive serial comparison covers W6 when the declared transport supports the retained overlap above. It cannot show that a fresh request **originated after supersession** by a still-capable X is rejected, or that a leftover side channel cannot reach the effect. For that W5 claim, use a trustworthy source binding through each relevant ingress and a provenance-sensitive gate, with an old-live control or a source and failure argument that excludes all surviving old issuers. Replacing by process exit alone would leave those obligations open. Testing both schedules with a relay also depends on the trusted gate truly seeing X's original identity. The pinned native manager erases that distinction in its current forwarding path.

**Continuation if selected.** After a candidate owner exposes a genuine authenticated W/P transition, decide whether the consumer needs live-coexistence W5 evidence in addition to the delayed W6 ordering. If it does, provision distinct admitted custody without assuming that logical replacement releases X's claims. If it does not, the authenticated retained-request test may qualify W6 with fewer runtime resources. Establish that the negative case was evaluated at the real sink and include a wrong-origin or current-restamping mutant as an instrument control. No runtime comparison, job dispatch or owner nomination is implied by this research.
