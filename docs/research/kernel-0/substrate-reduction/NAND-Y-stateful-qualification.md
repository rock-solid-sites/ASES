---
title: Stateful qualification paths for the NAND Y endpoint
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/NAND-pair-holder-logical-controller.md
  - docs/research/kernel-0/substrate-reduction/NAND-endpoint-receipt-cone.md
  - docs/research/kernel-0/substrate-reduction/NAND-command-observer-thresholds.md
last_updated: 2026-11-30
---

# Stateful qualification paths for the NAND Y endpoint

One value-bearing qualification signal can cover all four feedback and port input pins. Its event proof uses the same full-data baseline as the holder. It needs ordered, monotone changes between qualified states and a single consequential comparison with the current command target. A separate state-held receipt can limit the effect of a later data qualification drop on retirement. The state holding and the phase admission remain physical proof obligations.

## Share one received data value between command polarities

At each named NAND pin, take the two qualified flags `lo` and `hi` from a command or data observer. Let `M` be a two-input stateful cell with the agreement rule, applied at its actual inputs. On `00` or `11` it adopts that value and otherwise holds. Normalize every data qualification to the value of Y. A complement in the table refers to the digital flag and is paired with the other flag for the same pin. It cannot alone certify voltage.

| Path | Actual observed pin | Cell output |
| --- | --- | --- |
| Feedback true | Storage V5, `q_v` | `Fq = M(hi, ¬lo)` |
| Feedback complement | Storage U2, `b_u` | `Fb = M(lo, ¬hi)` |
| Port true | P1, `q_p` | `Pq = M(hi, ¬lo)` |
| Port complement | P4, `b_p` | `Pb = M(lo, ¬hi)` |

Group the actual received paths as `W=M(Fq,Fb)`, `V=M(Pq,Pb)`, and `K=M(W,V)`. Use `K` at one consequential endpoint data receiver. Keep W and V copies for diagnostics only unless their own downstream effects have a separate proof. Start with each path initialized to the settled Y, without unconsumed edge traffic. For each changed value, assume all eight normalized flag inputs traverse exactly one transition to the new bit while the command is held. Under the actual-input rule every parent stays old until both children arrive. It then changes exactly once. Induction through the tree proves the actual K acceptance is current and all eight paths have completed their transitions for that change. For a repeated value the paths stay qualified and the actual command observer supplies the new occurrence. Neither case requires a neutral return on K.

This tree is a valid completion circuit for the specified monotone episode, with no reversal until reuse. It does not generally implement a multi-input agreement device for arbitrary observations. For example, aggregate three inputs as `M(M(x,y),z)`, initially all zero. Deliver `x↑,y↑`, let the inner cell rise, and then drop x while z is still low. The inner result holds high. Now `z↑` can raise the output even though x remains low. An atomic three-input cell would keep the previous value. The example shows why the tree needs the qualified phase discipline. It cannot be ported to a profile with a queued data reversal or a qualifying excursion on an internal input.

## Accept the command identity at the comparison

The endpoint consumes the qualified active mark of U1 for set or V4 for clear. Its own local state retains the selected bit until return. Its receipt can issue only after this current target has been accepted at the same consequential comparison that consumes K. That qualification may use K consumed earlier under the restored phase invariant. The opposite command path never launches. A state-held receipt is set after this owned match and returned only after observing the selected command's current inactive mark. The known W and P stability still applies through the return.

If the receiver arms from a fresh active mark while an independently copied target remains old, it can accept an old K under that old target. Starting at Y=0, deliver the new set's active mark while retaining expected zero at the real comparator and holding the sustaining input back. A receipt can issue before data changes. The shared data path fixes stale *data copies* from the two-product network but cannot correct an old *expected value*. The local owner must consume the selected command, bind the actual comparison target, and only then permit a match to change the receipt. If those controls use separately delayed paths, the real comparison must acknowledge receipt of the target first or be structurally unable to act on the old one.

Keep the positive receipt and its return as distinct events. A state-held receipt can refuse to fall when a qualification signal drops after its positive event while the command remains active. That prevents the dropped qualifier from being mistaken for drive retirement. It does not make a published result correct if the storage or port condition assumed by the earlier high has become invalid. The baseline assumes stable qualification from acceptance through actual withdrawal.

## Choose the state-holding contract explicitly

A static CMOS generalized C-element is a candidate implementation family. Sparsø gives a transistor-level compound structure for set and reset functions of the form `z_set=a·b` and `z_reset=¬b·c`, and separates static from dynamic implementations. For a state-held receipt, the corresponding logical specialization is `set=match·active`, `reset=¬active`. Here `active` belongs to the same qualified current command used at both consequences, and the mode guard binds the current target before `match` can be consequential. The implementation must establish both branches' behavior at the actual state device. A decomposition with independently delayed set and reset inputs can have both active even when the Boolean expressions are exclusive. The topology is a candidate family, with no selected transistor sizing or library cell. [Sparsø, §6.4.5, Fig. 6.17](https://backend.orbit.dtu.dk/ws/portalfiles/portal/215895041/JSPA_async_book_2020_PDF.pdf#page=127)

The run permits unbounded dwell in a legitimate mixed input state while waiting for an independently delayed path. A device that holds solely on charge for a bounded time cannot establish that guarantee. If its state expires first, the receipt could change while an expected input is still missing. Retain a static holding path or supply an independently justified timed profile with a different availability contract. Power and a valid operating envelope remain premises. Static retention also has an entry obligation. If a parent consumes a newly observed output before the device's sustaining path is effective, later departure from the driven input condition can lose the output. A long-looking round trip through the holder supplies no lower bound on that interval under independently variable delays.

For qualification of a chosen cell, expose the actual leading input, hold the other input, and require the old mark to persist. Then deliver the missing input, observe the new mark at its consequence, and reverse one input while delaying the other. The state must remain at the newly accepted mark through that next mixed interval. Repeat with either input leading, for both directions. Characterize the physical envelope that warrants indefinite stable hold in the mixed state, since a finite trace cannot establish it alone. For the compound receipt, additionally withhold the current comparison target and drop the data qualifier while the actual command remains active. The former must block the positive and the latter must not impersonate the command's return. Initialization must set the actual storage, normalization cells and joins and close all consumers before establishing the first ready phase. Source logic does not supply initialization at the actual devices. [Sparsø, §6.5](https://backend.orbit.dtu.dk/ws/portalfiles/portal/215895041/JSPA_async_book_2020_PDF.pdf#page=128)

**Decision and assurance.** Keep one protected K comparison and a state-held receipt as the candidate topology for further qualification. The combinational receipt remains a conditional reduction when its extra branch coverage and stability are established. The tree and counterprefixes are hand deductions. A selected static implementation, actual comparator and loading bounds, an initialized fixture, and a protected realization of current-target acceptance and the reservation remain open. No electrical measurement, simulation, proof service or delegation was used.
