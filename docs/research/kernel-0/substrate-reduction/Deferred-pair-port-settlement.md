---
title: Deferred pair port settlement and false read retirement
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/NAND-pair-holder-phase-refinement.md
  - docs/research/kernel-0/substrate-reduction/Destination-acknowledged-pair-holder.md
related_documents:
  - docs/research/kernel-0/substrate-reduction/Selective-reset-evidence.md
last_updated: 2026-11-30
---

# Deferred pair port settlement and false read retirement

The optional early publication variant can wait for read input settlement only when it controls the pending changes at those inputs. Under one-hot routing, a stale selected data level can produce the **correct bit** and still make the read end incorrectly. A barrier before the next change to the affected bit suffices under ordered single-transition delivery. A repeated value or an unrelated bit change can pass that barrier if it leaves the pending data paths undisturbed.

The [pinned protected port proposal](https://github.com/rock-solid-sites/ASES/blob/96214ba075c96c02e3e9158b49e069bb941ad884/docs/research/kernel-0/substrate-reduction/Protected-pair-port-retirement.md#publication-versus-later-read-readiness) allows a commit at protected `R` before a separate P consumer becomes ready. The [baseline refinement](NAND-pair-holder-phase-refinement.md) waits for P input settlement and avoids this case. Here `R` has its own exact current-value and result acceptance evidence, the reference allows temporary read unavailability, and the live read port has no entitled old use at publication. Each read reserves a coherent selected image. Each rail has an independently delayed data path to its actual NAND input `d_b`, one protected routed enable at `g_b` and active-low output `z_b=NAND(g_b,d_b)`. The controller uses the received rise of the previously low `z_b` to infer actual enable retirement. Data paths and output paths deliver edges in order, with no bound on their relative delay.

## Two changes can give the right answer and the wrong close

Take X fixed and Y initially settled to 1 at storage and the port. Publish a change of Y to 0 and then a change back to 1, while withholding both resulting changes at the actual true-rail data input `d_1`. The following schedule respects FIFO delivery on each path.

| Event | Actual Y true rail at P |
| --- | --- |
| Read A is granted on current Y=1 and its selected enable arrives | `d_1=1, g_1=1, z_1=0`. A may consume the correct bit 1 while the port still shows the initial data level. |
| A has captured the pair and orders close. Hold the enable's fall in transit. | `g_1` remains high. |
| Deliver the first delayed data change, from the Y=0 publication | `d_1↓` causes `z_1↑`. Deliver this rise to the reader. Its apparent return can be consumed with the old enable still active. |
| Deliver the second delayed data change, from the Y=1 publication | `d_1↑` causes a late `z_1↓` on the old route. It can reach the output receiver after apparent closure. |

The observed pair for A and the legal publication history are intact. The read close guard has accepted a false proof about a physical input, and an old transition remains able to affect reuse. Reject the closure inference even if a stronger receiver happens to suppress the final pulse. The intended argument `z_b↑` implies `g_b↓` uses `d_b=1` continuously through the actual output's withdrawal. Freezing authoritative Y during the read does not freeze transitions already in the data transport. A probe at the source or a result comparison alone misses this distinction.

## A barrier before another value change suffices

For each bit, mark a propagation obligation when its source value changes. Keep it until both actual P data inputs have accepted the code of that change. While the obligation is pending, hold any later value change to the same bit outside its installation. Nonchanging commands and writes on the other bit can proceed if their actual drive, feedback and read paths satisfy the existing isolation contracts and emit no data excursions on this bit. Read admission and all other conflict rules remain as in the baseline. A result at R does not discharge this additional port obligation.

Induct from a known settled pair and empty channels. After a bit changes, each P data input starts at the old value and owes its single transition to the new value. While no second change may enter either branch, a qualified observation of the opposite value at each actual pin proves that that branch is settled for the current bit. This must use actual sink evidence or a separately proved proxy. Readiness can also be observed one rail at a time. The selected output's actual assertion implies that the selected data reached the required level in this protected use, even if the unused data branch has yet to settle. That implication depends on the same one-pending-change rule and cannot discharge the unused path.

Under the barrier, after read acquisition the selected data input is already high for the correct bit or rises once toward it. Once high, it stays high through receiver withdrawal because of exclusive read hold and the absence of older pending reversals. The active-low output can assert once when both inputs are high. After the reader accepts the complete attributed pair, the holder releases only the selected enables. Their actual output withdrawals then certify actual enable retirement. The unselected enables were never armed. Restore the port's idle state before the next read, and retain any remaining unused-data obligation before a later bit reversal.

If R already owns the exact committed data, this variant need not wait for a passive P branch to publish or to acquire a protected read that may wait for actual acceptance. For example, a delayed Y path from `00→01` can remain pending across `01→11` or a committed `pair(3)` from `11`. It blocks a subsequent Y reversal until its old input propagation is settled. The example assumes the commands that leave Y unchanged produce no Y data excursion, including during withdrawal. A repeated command with a physical glitch would require a different channel contract. R acceptance, response retirement and data propagation are distinct lifetimes even when they share a holder.

## What an alternative must distinguish

When consecutive reversals can enter the same raw branch, an exact close proof needs some other way to establish that the selected data will stay high through enable retirement. A stable copy independent of that branch or a protected terminal marker with actual sink coverage can provide the missing evidence. Direct enable-pin sensing can repair the inference about the enable, but it leaves a potentially nonmonotone stream of old output events that must still be consumed or isolated before reuse.

For an unbounded FIFO of faithfully delivered changes, consider a monitor whose only delivery evidence is the sequence of pin edges. From a settled high, queue any even number of changes without delivering them, so the final source bit and actual pin are both high. Compare two such histories with queue lengths `n<m`. If the monitor has the same decision-relevant state, deliver the identical first `n` edges and withhold the rest. The shorter history has reached terminal settlement. The longer can still present a falling edge. A monitor that must eventually recognize the shorter settled case must either have distinguished these histories or obtain another terminal witness. With a bound of `K` queued changes, there are `⌊K/2⌋+1` distinguishable even queue lengths in this family. This is a lower bound on combined decision-relevant states for the specified raw-edge monitor with eventual recognition. It neither assumes nor requires an unbounded counter for the paced one-change design. It also does not apply to a transport that safely coalesces old changes or supplies a protected completion signal that the monitor can consume.

## Proof target and cheapest discriminator

For a proposed early publication controller, identify the exact guard that prevents a new Y reversal while an old actual P rail change is pending, and show how it learns settlement of both actual data inputs. If the guard uses an active output, withhold settlement on the unused input and attempt the reversal. An implementation that attributes both input settlements to the active output has lost one branch. For a design admitting both reversals, use the table's schedule and require either retirement independent of the false rise or structural suppression of the old rise and fall at the consequential read receiver. Once the legitimate path is supplied, require a successful read and a subsequent correct reverse-polarity read.

**Assurance.** The counterprefix, barrier induction and monitor-state bound are hand deductions. Confidence is high for the specified ordered-edge model. Physical pulse delivery, no-excursion behavior through stutters, actual enable/data sensing and controller-to-sink correspondence remain open. The baseline retains full port readiness before publication. This alternative applies only where R is independently qualified and temporary read delay is permitted. No simulation, hardware, remote proof execution or delegated review was used.
