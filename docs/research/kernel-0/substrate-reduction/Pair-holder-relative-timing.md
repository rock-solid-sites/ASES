---
title: Relative timing obligations at the pair holder's actual sinks
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Report
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Feedback-qualified-Y-storage.md
  - docs/research/kernel-0/substrate-reduction/Protected-pair-port-retirement.md
  - docs/research/kernel-0/substrate-reduction/Transition-acknowledged-changed-cells.md
last_updated: 2026-11-30
---

# Relative timing obligations at the pair holder's actual sinks

Timing can replace an explicit receiver acknowledgement when it establishes the same particular event order at the consequential destinations. A nearby probe and an observed source sequence do not establish that order. For the proposed pair holder the relevant comparisons are direction-specific. Slower feedback, slower write release and slower read-enable withdrawal have different effects. This yields a bounded timing alternative to the feedback-sensed and port-drained candidates.

## A local certificate

For one source event `u`, let `A` be the required actual receiver event and let `B` be the first later action that would be unsafe before `A`. Use `d_A(ω)` and `d_B(ω)` for their times from `u` under a whole allowed assignment `ω` of delays, levels and state, including the causal gate dependencies. If device behavior requires input `A` to precede `B` by a margin `m(ω)`, the certificate is

```text
inf over allowed ω of [d_B(ω) - d_A(ω) - m(ω)] ≥ 0.
```

Use a strict positive margin when equality is outside the component or event contract. This proves the declared inequality for all assignments in the envelope. When maximum `d_A`, minimum `d_B`, and maximum margin can be chosen independently and attained, comparing those three extrema is exact for the inequality. When they are correlated, the separate-extrema check is conservative. For example two routes can have a large common delay that cancels in the difference. The fast-path bound must still hold in every allowed corner and mode. A measurement of one paired trace proves its own slack only. [Stevens, Ginosar and Rotem, *Relative Timing*, §§4–5](https://my.ece.utah.edu/~kstevens/docs/rt-paper.pdf)

An explicit acknowledgement forces `A` to occur before releasing `B` in every event model execution. A relative timing constraint restricts an otherwise legal interleaving where `B` could overtake `A`. It does not add a mechanism by which `A` delays `B`. If the candidate still permits that interleaving, a downstream tap claimed to establish `A` is insufficient unless it causally covers `A` or is proven conservatively late. No general equality of fanout delays is needed. The obligation is the direction of the inequality for the particular consequence. [Martin, discussion of isochronic forks](https://resolver.caltech.edu/CaltechCSTR:1990.cs-tr-90-02)

## Bind the comparison to the mechanism

| Path | Required event or lifetime | A discriminating violation |
| --- | --- | --- |
| NAND set retention | Compare the falling complement reaching storage U pin 2 to release reaching the set pin 1. From `B↓` at its source, the second path can run through a detector, controller and release driver. A longer trip to U pin 2 is unsafe. | Let the detector and port see the correct pair. Then let the actual release reach U first and permit its enabled output fall. This is the [feedback countertrace](Feedback-qualified-Y-storage.md). |
| NAND clear retention | Compare the falling true rail reaching V pin 5 to release reaching clear pin 4. The set-path timing values cannot stand in for this opposite transition. | Delay that feedback to V instead and show the complementary recovery of the old level during release. |
| Direct control macro | Compare each actual assertion and release at the same control pin to the minimum low pulse width. Also prove the old control is high before the other becomes low, at both receiving pins. | A success on a same-value offer may show no output edge and provides no pulse-width evidence. A short pulse, or simultaneous low controls allowed by the wiring, defeats the stated qualification. |
| Live-port reopen | At each P gate that can respond, prove data stable before enable can produce a consequential rail. Alternatively drive a receiver that waits for phase-typed completion at its actual input. | Delay Y at P while enabling new X. A detector on the branch preceding that Y input can see the new pair before the port does. |
| Live-port close | Gate enable withdrawal must reach each potentially activating P input before its data becomes active for the following write, unless survival is rendered harmless at the actual consumer. | A quiet inactive rail can assert after spacer, as shown in the [port countertrace](Protected-pair-port-retirement.md). |
| Four-phase ACK reuse | `JY↓` has to retire after the observed phase's high and before the join can count a next receipt. A bounded path from `E_Y↓` suffices only with the one-high/one-low FIFO condition and exclusion of source reassertion. | Allow an old `JY=1` with a fresh X completion, and Y still old. Waiting the wrong branch or verifying only source idle leaves the history possible. |
| Changed-bit transition ACK | The next Y transition is disabled until the previous *corresponding* receipt is observed, still independent of the time since request. All underlying write controls have retired before `e_Y` changes. | Emit receipt early and allow the opposite command to catch up with a previous release at the actual pins. The lack of an ACK spacer has not removed this local obligation. |
| Snapshot port | At `74HC573D`, LE-high width, D setup before LE fall, D hold afterward, and downstream receipt all have distinct witnesses. Source delay through the next install cannot invalidate a held snapshot after actual closure. | An early source release lets the next X arrive at its D pin while Y still belongs to the old pair. Verify the physical aperture even when the returned pair happens to be correct. |

For the set case with a simple shared-origin model, write `f` for the fall delay from `B` producer to the actual feedback input, `a` for the fall delay to the manager's detector and `r` for the elapsed release path from detection to the storage pin. With no other gating, the required inequality is `a+r-f ≥ m`. Lengthening the detector branch increases this margin, but lengthening the sustaining feedback decreases it. A guard delay after actual feedback arrival is a different candidate. If a latch timing requirement is expressed in pin voltages or thresholds, use those exact measurements, including probe loading, in its calibration. A logical net name shared by those places does not assign them one time.

## What can be removed

The proposed timed variant removes selected feedback or enable-return wires when the local directed inequalities are justified. It keeps the same no-periodic-clock construction, phase-owned result and retired protected boundaries. The fully sensed digital variant does not need a numerical cross-branch delay bound for the listed ordering if its sensing and input-stability contracts really reach the actual sinks. A packaged controller can move the trust boundary inside a characterized macro. Its simulation or pin truth table alone leaves internal feedback, minimum-width, resolution, and pulse-rejection assumptions open. Holding only one consequential consumer fixed can remove unnecessary global join branches. An observer included in the promise still needs causal or timed coverage before its use.

If the relevant physical branches can be delayed independently with no finite upper bound, an implementation that waits only for a finite noncausal guard cannot establish a required order. Take any positive execution in which it eventually enables `B`. Extend the delay of `A` past that finite trace without altering the information that gated `B`. The earliest `B` remains possible. If the downstream suffix of the appropriate table row can occur, this violates its contract. A local upper bound, causal indication, or structural absence of that harmful suffix is necessary in this setting. Demanding an external periodic clock does not follow.

## Preparation decision

The cheapest timed comparison holds the protected holder and consumer fixed and varies only the NAND feedback coverage. Record both actual feedback and actual release pins and compute directional slack. For a zero-assumption model control, independently hold feedback past release and require the model to expose the subsequent allowed `Q` fall. For a physical measurement, the fault/delay mechanism must preserve the meaning of the pin events and receiver thresholds. Delaying the monitor instead of the feedback can make the failure less likely. A configuration with no way to vary, observe or conservatively bound the critical difference is inconclusive. Keep the sibling port- and stale-ACK controls for checking the claimed whole composition, without changing the settled oracle.

**Assurance and status.** The inequality and delayed-event obstruction are mathematical results relative to the declared event and path models. No interval set, board, extracted netlist, placement, measured margin or independent review is supplied. The component limits and the relative timing method come from the cited sources. This plan remains blocked for simulation or device execution until its exact candidate, scope and authority are registered.
