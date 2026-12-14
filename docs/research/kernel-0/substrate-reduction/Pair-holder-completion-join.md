---
title: Completion join at the consequential pair-holder inputs
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Report
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Destination-acknowledged-pair-holder.md
  - docs/research/kernel-0/substrate-reduction/Pair-holder-completion-dependencies.md
  - docs/research/kernel-0/substrate-reduction/Transition-acknowledged-changed-cells.md
last_updated: 2026-11-30
---

# Completion join at the consequential pair-holder inputs

One completion signal can report both the all-high and all-low cuts for two independently delayed receipts. It needs state if either receipt can lead in either direction. A Muller C-element gives this behavior at its actual inputs under its stateful-cell contract. Two combinational detectors can provide separate assertions. If their inputs are independently forked, their Boolean truth tables alone do not establish that both detectors refer to the same phase.

## Single-signal lower bound and construction

In the four-phase holder, X and Y send one high and one subsequent low at the real `JX`, `JY` receivers per selected phase. The positive aggregate `k↑` is allowed only when both have reached high. The terminal aggregate `k↓` is allowed only when both have reached low after the highs being retired. Initialize all low. In either direction each input can change first. The intermediate vector `10` is possible on the way up from `00` and on the way down from `11`. The aggregate must stay low in the first case and high in the second. A stateless Boolean function of the two actual levels cannot satisfy both. The same contradiction uses `01`. This is a lower bound for one untimed untagged aggregate with this particular two-direction promise. Two separate indicators or a companion phase input can serve a different contract.

Take a two-input stateful cell with the Muller rule `00→0`, `11→1`, and hold otherwise. Attach it at the join's actual receipt inputs. With independent monotone changes in a phase, a transition to high follows both highs, and a transition to low follows both subsequent lows. The controller holds each sender's high until that aggregate high has been observed at its actual consequence point and publication releases the phase. It then observes aggregate low after that observed high before local rearm. The interval during which `k=1` is not on its own a receipt for anything new. In each phase the newly observed edge remains downstream of the exact terminal events. This removes a second aggregate output or a global sample edge in the event model. Physical stability of the stateful cell and the controller's own aggregate input path remain part of the proof. [Sparsø, §2.2 and Fig. 2.7](https://orbit.dtu.dk/en/publications/introduction-to-asynchronous-circuit-design/)

## Reject forked and decomposed shortcuts

**Separate all-high and all-low indicators.** Let `H=JX_h∧JY_h` in the high detector and `L=¬JX_l∧¬JY_l` in the low detector. At the start both branches per receipt are low. Deliver both highs to H but deliver only the X high to L. Even an observed deassertion `L↓` has established only one high in the low detector's cone. After H has produced the positive result, the holder asks for withdrawal. Deliver X's withdrawal to L while Y's high is still in flight to that detector. L reasserts, with Y's delayed high and low still pending. At the source both senders have performed their proper ordered operations. Detecting a fall and subsequent rise of L does not prove Y's branch completed its entire cycle. If rearm and a future use rely on terminal retirement at L, a stale transition can still reach the consequential guard. The two-detector design can use a physical relative timing condition, a separately acknowledged high at each low-detection branch, or phase-custodied per-input receiving cells. There is no shared-branch problem when both facts are projections of one already qualified local state.

**Generic Boolean C-element decomposition.** The memorizing formula is `k = (a∧b)∨(a∧k)∨(b∧k)`. In a naive network of independent gates and forked feedback, let `a=b=1`; the first product raises `k` through the OR gate. Before the holding product `b∧k` can reach its actual OR input, allow `a↓` with `b=1`. The supporting first product can fall while neither holding product is visible. This admits a `k↓` that claims completion of both withdrawals even though b is still high. The steady Boolean equations of the network have not supplied the state-holding transition contract. A static characterized C-element, an explicit proof of the sustaining product at each relevant input, or a directional timing bound is needed. A symmetric check is required when b can fall first. This is the join analogue of the actual feedback condition at the Y storage cell. [Y retention deduction](Feedback-qualified-Y-storage.md) · [Stevens et al., relative-timed C-element example](https://my.ece.utah.edu/~kstevens/docs/rt-paper.pdf)

## Keep the selected footprint explicit

The two-input construction assumes every participating input rises in the phase and later falls. Skipping an unchanged cell without giving its input an explicit completion meaning prevents the all-high guard. Feeding it a synthetic value routed by a stale footprint can instead bypass a changed cell. If a candidate skips, freeze the changed set from the qualified predecessor and use per-participant transition receipts, or separately retire the masking control and prove what each dummy input means. Neither arbitrary gating of one pin nor a no-op's steady output substitutes for the occurrence. A single all-high event cannot distinguish commit stutter, denial and idle unless the binding and resolution path do so. [Changed-bit construction](Transition-acknowledged-changed-cells.md)

## Smallest preparation

The first join-only comparison uses four monotone patterns: X before Y and Y before X on assertion, and each order independently on withdrawal. Delaying Y's high only in the low-detection branch adds the decisive fork control. In the naive C decomposition, delay the holding product while retiring the first input. A correct one-bit cell stays high during that mixed withdrawal; an independently observable premature fall rejects the claimed acknowledgement. After release of the appropriate hold, require a legitimate aggregate transition and a subsequent correct operation. Observe actual gate inputs, aggregate input to the controller and the publication/rearm uses, since an unconsumed diagnostic pulse gives a different consequence. The cheapest next source work is to pin a real stateful-cell, or two protected per-input receive/retire latches, and map them to these events.

**Assurance and status.** The lower bound and counterhistories are event-model results. The cited C-element describes the intended stateful contract. A particular implementation and its input thresholds, fork timing and feedback are unresolved. No join was simulated or measured. Any such qualification must be admitted under its exact selected component and delay model.
