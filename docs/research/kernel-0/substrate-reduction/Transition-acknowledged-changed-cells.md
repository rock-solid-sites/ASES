---
title: Transition acknowledgement for changed binary cells
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Report
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Feedback-qualified-Y-storage.md
  - docs/research/kernel-0/substrate-reduction/Destination-acknowledged-pair-holder.md
  - docs/research/kernel-0/substrate-reduction/Event-driven-boundary.md
last_updated: 2026-11-30
---

# Transition acknowledgement for changed binary cells

A holder with an exclusive, qualified predecessor can send the new value of a *changed binary cell* on the request wire itself. The request level must change on every actual write to that cell. A return transition to the same level after each write, and a separate target-data wire for this two-value command, are unnecessary in the ordered-channel model. Receipt still has to follow actual settlement and retirement. A single global phase toggle shared by endpoints that can skip a write does not have the same property.

## Exact contract and construction

Keep the two protected work bits, one holder, one admitted pair offer at a time, and a closed and drained write interval from the [existing model](Event-driven-boundary.md). For the qualified old and reference next image `s,t`, let `D = { i | s_i ≠ t_i }`. These are data decisions under the retained capture and guard, including whether the reference result is a denial. Compute `D` before any cell is written. A denial performs no cell update. A committed stutter has `D` empty and keeps its own attributed commit. Fix an initial protected stable state with no in-flight events and, at every endpoint, request `r_i`, producer acknowledgement `e_i`, join input `j_i` and installed bit equal to its initial value.

For `i ∈ D`, move the protected request output to `t_i`. At the endpoint, the new request differs from the last acknowledged value. A one-shot local controller holds that request value, drives the corresponding `S_n` or `C_n` at the actual Y storage input and consumes the request once. It waits for self-retention and port-input settlement, releases the write, and establishes actual command idle and disposal of every older effect that could still change the destination. Only then does it move `e_i` to the accepted request level. No further transitions of that receipt are permitted until a new accepted request. On the NAND realization use the [receiving feedback and read paths](Feedback-qualified-Y-storage.md). For the packaged comparator the specified command width also applies. The request level remains fixed until another change to this same cell. The two-phase interface is between the holder and the endpoint. A timed or four-phase *internal* write sequence may still be needed to realize the endpoint.

For `i ∉ D`, keep the channel idle. The predecessor invariant plus exclusion of new and old writes establish that the bit still equals `t_i`. The holder waits for `j_i = t_i` for every `i ∈ D`, with `j_i` consumed at the actual join. The attributed publish remains one-shot in its bound holder phase. Complete or retire the outcome protocol and observer uses under the existing contract before admitting any conflicting change. Request and receipt wires may delay independently, but each reliable ordered channel has one transition per changed-cell event. Their consequential sinks have no independently reusable old activation. Decoding the two request levels into S/R pins and detecting the two receipt polarities are separate circuit obligations. [Sparsø, §§2.1.1 and 2.4.2 on transition signalling](https://orbit.dtu.dk/en/publications/introduction-to-asynchronous-circuit-design/)

## Why equality at the join is fresh

Induct on completed captured offers. Before an offer starts, each `j_i = s_i`. For a changed cell, `t_i` is the opposite value, so its equality test is initially false. A prior edge cannot later create a match. There was one edge for the last write to that cell, the previous join had already consumed it, and the source emits no extra edge between writes. The first match in the new phase therefore follows the new request's progress through that endpoint, including its physical release and retirement. The destination equals `t_i` thereafter until the next authorized change. Unchanged paths retain the already stable bit. Thus all destinations equal `t` when the single bound resolution publishes. Join and data cannot be reused until the relevant consumer closure, and unobserved installations can be hidden under the prior port contract.

For every finite sequential list of accepted or denied pair offers, select finite deliveries of the required edges, allow the locally owned writes and releases to complete, and perform publication and observation. The construction gives a positive witnessing run and tolerates disappearance of the original executor after protected capture. It makes no deadline or fairness inference. Two successive equal offers can give identical levels throughout the data channels. The holder's fresh captured token and its attributed handoff, including for an empty `D`, distinguish the two resolutions. With no such occurrence evidence, one submitted stutter and two submitted stutters could present the same entire data-wire history.

**What moved.** On the external Y write channel the request and receipt each change once per Y change and need no extra spacer transition. The established bit itself supplies the alternating phase labels. In-flight acceptance and actual receipt still require protected state or a structural equivalent. Reading Q as the receipt would mistake the first driven output transition for retention and terminal release. Moving the receipt to the consequential destination, or closing that destination through a distinct check, remains necessary. A still-valid old outcome token likewise cannot be left enabled merely because the new write uses a different polarity.

## Counterexamples to weaker reuse

| Weakened mechanism | Admissible prefix that separates it |
| --- | --- |
| One global toggle, skipping idle endpoints | Start at `XY=00`, with global and both local receipts `0`. Commit `00→10` and toggle only X's traffic to global `1`. Now attempt `10→11` with global phase `0`. Y's request and join are already `0`. The Y request can be lost as no transition, and the Y equality is already true even while actual Y is `0`. There is no race needed. |
| Allow a second write to Y before its prior receipt reaches the join | A request can toggle back to the observed old receipt. Comparing equal levels then passes while an intervening Y write is still in flight. Tag width alone does not establish consequential retirement under arbitrary reuse. |
| Emit the receipt before local release | If Y emits after the driven value but before its set pin has returned high, a following clear can assert while set remains active at the device. The NAND and direct-set/reset comparators can enter the two-high invalid condition. Reaching the desired port bits first does not prevent the conflict. |
| Use the result level to create occurrences | Two captured authorized `pair(3)` offers from `11` have no changed cells. A result path that only reacts to data edges loses both resolutions, or an unconsumed old result is reported twice. |

More generally, in an equality-only reusable receipt scheme with a selected expected label, if the expected label is already visible at the consequential sink before a command whose effect remains independently delayable, the equality is vacuous for this command. The holder needs a new distinguishing label or a fresh causally tied acceptance condition. For a finite two-level label, a transition on every participation and one in-flight transaction per participating endpoint suffice. A shared toggle can work if *every* endpoint acknowledges *every* phase, or if the holder separately proves that all participating endpoints start at the other label. The per-bit construction has this property from the actual changed footprint. It is specific to binary overwrite with a verified local predecessor. More general-valued writes require a distinct coding and freshness argument.

## Candidate-specific discriminator

Compare against the return-to-zero interface while using the same cells, protected port and boundary oracle. After `00→10` (X only), ask `10→11` (Y only), then `11→10` (Y reverse), and submit a same-value `pair(1)` twice. The phase/source record must identify exactly the X and Y channel transitions and both stutter outcomes. Hold the consequential Y receipt at its old level after local output settlement. A correct changed-only interface waits for the new receipt for either polarity despite the port already looking correct. Test the weakened global phase with Y never delivered and show the missing trigger or early attributed result. Separately try a following opposite command while delaying the previous release at the physical storage pin. The expected robust behavior is exclusion of that command until the old write has retired. Record actual storage/control pins, port inputs, `e_Y`, `j_Y`, and the protected outcome accept. A delayed local positive plus a genuinely released result distinguishes a safe stall from a permanently disabled circuit.

**Assurance and status.** This is an induction and explicit counterexecutions in the declared finite event/channel model. A concrete transition-controlled local sequencer and its receiving conditions remain unspecified at netlist level. Neither propagation nor pulse fidelity follows from this report. No simulator, hardware experiment or new proof replay ran. The discriminator awaits candidate freeze, qualified fault/probe paths and admission.
