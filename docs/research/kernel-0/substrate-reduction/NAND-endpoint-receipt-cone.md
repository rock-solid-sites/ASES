---
title: Receipt logic for the NAND Y endpoint
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/NAND-pair-holder-logical-controller.md
  - docs/research/kernel-0/substrate-reduction/NAND-pair-holder-phase-refinement.md
related_documents:
  - docs/research/kernel-0/substrate-reduction/NAND-receiver-release-decision.md
last_updated: 2026-11-30
---

# Receipt logic for the NAND Y endpoint

The endpoint's receipt can be formed by two AND terms and one OR under the held-command baseline. A selected term must receive the qualified command at its own input and receive the current qualification for feedback and port data. The data qualification must stay true through the receipt's return. The main qualification cost is establishing that an unused data branch cannot supply an old assertion when the opposite command next selects it.

This is a gate-level event argument for the [logical controller](NAND-pair-holder-logical-controller.md) at draft PR #144, using the Y pins, four-phase receipt and full actual P readiness from PR #143 at `96214ba075c96c02e3e9158b49e069bb941ad884`. It covers the endpoint output `E_Y` and the causal path to the real `J_Y` receiver. The holder, result seal and read reservation keep their separate contracts.

## Map the two command polarities

Keep one observer per actual command pin. For the set pin U1 let `A_1=M(low_U1,¬high_U1)`, and for the clear pin V4 let `A_0=M(low_V4,¬high_V4)`, where `M` is an initialized two-input stateful cell. At its actual inputs, it sets on `11`, resets on `00` and otherwise holds. Here `¬high` is the digital complement of a qualified high **flag**. It is paired with the corresponding qualified low flag, so it cannot establish an active command by itself. Each observed low and high leg must traverse its two flag paths to this one cell. Initialize both active marks to zero with actual command pins inactive and observer paths empty.

Use a data qualifier `D_b` for each target `b`. Its value certifies the current target at the W guard and at both actual P data inputs. It is available while all public read outputs are disabled. In particular, `D_1` requires P1 high and P4 low, and `D_0` requires P1 low and P4 high. A candidate NAND mapping for the combining logic is

```text
N1 = NAND(A_1, D_1)
N0 = NAND(A_0, D_0)
E_Y = NAND(N1, N0)
```

`N1` and `N0` name actual inputs at the final NAND when discussing arrival. Give the two disjoint products their own paths. They can occupy three gates of another Quad NAND package. The stateful command observers and W still require a characterized cell or a discharged circuit contract. A Boolean feedback equation for such a cell does not establish its state holding under independent path delay. See the [pinned completion-join counterexample](https://github.com/rock-solid-sites/ASES/blob/96214ba075c96c02e3e9158b49e069bb941ad884/docs/research/kernel-0/substrate-reduction/Pair-holder-completion-join.md#reject-forked-and-decomposed-shortcuts).

### Required conditions at the actual gates

- The selected command observer has exactly one active transition and one inactive transition per accepted command, in that order. The assertion follows the current actual pin entering its qualified low region. The return follows the actual pin entering its qualified high region. Until an accepted return, the next command remains blocked. The unselected observer stays inactive at its actual product input throughout.
- When a product is armed, the selected actual `D_b` input is a qualified stable high for a repeated value, or starts low and makes one qualified rise for the current change. A prior phase's unconsumed readiness transition cannot arrive at that input. Once high it stays high past the actual product's return and until the holder can admit another command.
- Gate paths begin settled and transmit the indicated monotone changes. The inactive product stays disabled. There are no other paths from command, data or diagnostic signals into the receipt. On the final path, the holder consumes high and low at the same real `J_Y` receiver.

Starting idle, both product outputs are high and the receipt is low. The selected product can fall only once both of its actual inputs are high. Its fall reaching the final NAND raises the receipt. This remains true if command and data arrive in either order. A repeat uses the already settled data but still needs the fresh command observation. While the holder waits for `R), both selected inputs stay high and the other product stays disabled. After publication the holder releases the selected physical command. The data stays qualified, so the selected product can rise only after the command observer returns to zero at that product input. That rise reaches the final NAND and lowers the receipt. With both real join edges observed in sequence, the entire used path is back to idle. These monotone dependencies supply the local high and low of the baseline without a separate receipt latch.

This reduction makes stability through the return a safety condition. If data qualification drops while the actual command remains active, the selected product can rise and cause an early receipt low even though the command observer is correct. A correctly counted return can then allow an opposite command too early. The state-held endpoint from the earlier controller can decline such a return until it has independently consumed the idle command. It still needs the data stable for valid publication and retention.

## A dormant copy can defeat the minimum gate network

Suppose separate data qualification branches feed `D_1` and `D_0`. Start with Y=0 and both branches settled. During a set, deliver the correct new W and P input evidence to the `D_1` branch. Delay the withdrawals to the receiving inputs that hold `D_0=1` at its product, even after the actual W and P inputs have settled to Y=1. The set makes a proper receipt cycle. The dormant product could not change while `A_0=0`, so that cycle gives no observation of the delayed data paths in the dormant product.

Now arm clear and hold the current sustaining feedback `q_v` at V5 high. The old `D_0=1` can still enable the selected product as soon as `A_0` arrives. The actual clear command is fresh and `J_Y↑` is a fresh receipt edge. Neither event makes the data evidence current. The receipt count can pass while the leaf has yet to qualify retention. FIFO delivery on every path permits this trace. It uses one set and one clear.

Thus the three combining gates are sufficient only when the receiving data paths meet their own reuse condition. One option is to consume each normalized data condition in one protected state and compare that value with the locally retained command target there. Any physical copy between that state and a gate that can issue a receipt still needs causal coverage. A second option is to prove, before opposite reuse, that both data qualification branches have reached their actual consuming inputs for the last qualified value. A qualifier measured at its producer supplies no such proof. An unused branch that is structurally incapable of creating a later receipt needs no retirement observation.

The lower cost of one fewer receipt latch must therefore be assessed together with the data route it needs. The baseline stateful sequencer is the reference for the candidate comparison. The three-NAND network is a conditional reduction when the required actual-pin stability and fanout closure follow from the selected physical arrangement.

## Cheapest distinguishing traces

| Withheld event at its actual consumer | Required result |
| --- | --- |
| Old high flag retirement on U1 or V4 while the commanded value is otherwise qualified | The command observer holds at idle and no receipt high arrives. After the appropriate flag transition, a positive continuation uses the exact command. |
| Current sustaining feedback at V5 during a clear after a set, while the dormant `D_0` path holds the old match | A safe data path cannot produce a current receipt high. If the old branch can do so, discard that implementation of the combining network. Deliver the current data evidence and require a proper return and later opposite phase. |
| Actual command return after a valid high, with a deliberate qualification drop on the selected data input | A state-held receipt stays asserted pending idle command acceptance. The three-NAND form cannot meet that stronger fault contract unless its data path excludes the drop. |

The first two cases also need a same-value positive to show that the controller has not required a data change as evidence of a new command. Keep the X path and result policy fixed. These are proof and fixture preparation, with execution subject to separate admission.

**Assurance.** The combinational path proof and two-phase counterprefix are hand deductions in the qualified event model. Circuit-level state holding, path stability through release, actual fork coverage, initialization and electrical compatibility still require evidence. No simulator, hardware, remote proof or delegation was used.
