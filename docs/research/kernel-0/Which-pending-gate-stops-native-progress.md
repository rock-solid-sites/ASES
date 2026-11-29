---
title: Which pending gate prevents native Work Unit progress?
version: 0.1.0
program: ASES
layer: Research
document_type: Source Analysis
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Separating-pending-effects-from-candidate-disposition.md
  - docs/research/kernel-0/What-survives-loss-of-the-native-witness.md
  - docs/research/kernel-0/Joining-native-owner-and-effect-evidence.md
last_updated: 2026-11-29
---

# Which pending gate prevents native Work Unit progress?

Scoping the native owner's pending-effect rule to independent attachments would still leave a shared progress dependency in the current F4 sink. It compares the entire journal cut with the witness before every managed request that can append. An unconfirmed event, even an authority-management event with an empty F3 effect map, can prevent all new appends to that journal. A proposal promising independent progress must cover both boundaries in the declared fault profile. [Pinned F4 check and publication](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-i-sol-integration/evidence/sources/receipt/research/phase-i-t18-sink-order-20261103/published-cut/cut_sink.py#L95-L131) · [F3 pending guard](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-ownership/native_sink.py#L115-L135)

## Four informative cuts

Assume the same live journal and owner, stable bindings, and an otherwise eligible request with a fresh key. “F4 matched” means a fresh authenticated witness check confirms the exact full replayed local journal cut and authority vector. An unavailable witness has the same append refusal as a mismatch, but leaves less evidence for repair.

| Cut | Full F4 cut matched? | Selected F3 pending? | First gate this input reaches that can prevent an append |
| --- | --- | --- | --- |
| Clean baseline | Yes | No | Neither of these gates. Other authority and effect checks still apply. |
| Eventless reserved A | Yes | Yes | F3's pending test. The captured A1–A3 case reached this boundary. |
| A locally appended and its CAS did not advance the witness | No | Yes | The F4 check short-circuits before the native append guard. Existing captures show the mismatched cut and separate cold-start refusal. |
| An F4 management change locally appended and its CAS did not advance the witness | No | No | The same F4 check short-circuits. This is a source-derived case without a new F3 effect or pending dependency. |

An ACK lost **after** the witness accepted the new cut gives a different case from an unsuccessful publication. The next fresh successful check can see the full cut. A retained `local` A in F3 can still block another native effect, while the current F4 management routes may proceed. Thus a client publication error, an F3 pending record and a live witness mismatch cannot be substituted for one another. [Run-10 publication controls](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-publication-reconcile/REPORT.md) · [A1–A3](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-pending-admission/IMPLEMENTATION-REPORT.md) · [Managed event and F3 bypass](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-i-effect-admission/admission_sink.py#L31-L38)

## Implications for a refinement

- For **independent candidate disposition** in a sealed domain, examine its own native management path. It has an F3 guard and does not reach the F4 request wrapper. Material and evidence independence can therefore help that path even while F4 refuses appends. [Candidate case](Separating-pending-effects-from-candidate-disposition.md)
- For **independent fresh protected appends**, the scoped F3 predicate is insufficient if every path relies on one exact full F4 cut. Availability under the mismatch requires a bounded way to settle or safely recover that shared cut, or a design that can publish an unaffected effect independently. Separation by Work Unit name or logical attachment alone leaves the shared check intact.
- For **historical observation of an older effect**, authenticated membership in a retained published prefix can remain provable when the full local cut is unavailable. That certifies the old outcome only. It supplies no permission to ignore the unconfirmed suffix on a fresh write. [Prefix-based settlement distinction](Settling-published-effects-below-the-journal-tail.md)
- For **prospective work after owner rollback**, an empty F3 pending set can also hide a missing F3 entry even when the F4 cut matches. Ledger agreement and owner currentness must already justify using the two gates as decision authorities. [Ledger comparison](Joining-native-owner-and-effect-evidence.md)

The same classification applies to multiple positions in one future sink if the new positions still use its current global check. The pinned one-descendant profile supplies no direct native history of independent same-sink writes. A consequential follow-on would first declare whether the consumer needs attachment-local progress under a still-unconfirmed management event. If it does, compare the same independently eligible operation behind an eventless F3 reservation, a mismatched F4 cut and a positive restored control. Use retained cut bytes, actual witness state and evidence that identifies the gate reached. The prior captures support the stated cuts. They do not contain that independent same-sink positive history, and no runtime comparison was made here.
