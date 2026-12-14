---
title: Control contract for the NAND pair-holder candidate
version: 0.2.0
program: EDASES
layer: Research
document_type: Research Report
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/NAND-Y-discriminator-plan.md
  - docs/research/kernel-0/substrate-reduction/Protected-pair-port-retirement.md
  - docs/research/kernel-0/substrate-reduction/Protected-read-write-handoff.md
  - docs/research/kernel-0/substrate-reduction/Pair-holder-completion-join.md
last_updated: 2026-11-30
---

# Control contract for the NAND pair-holder candidate

The NAND leaf, return-to-zero receipts and one-hot routed read port compose under a single local reservation and explicit endpoint contracts. The holder can keep all authority and retirement control after capture, without a periodic shared edge. This is a reference transition system for evaluating implementations. It identifies the remaining controller and receiver contracts that a circuit must discharge.

## Scope and interface

Retain the independent-profile work pair and exact `pair` offers used by the [prepared discriminator](NAND-Y-discriminator-plan.md). The slot captures stable lane origin and exact target, using independently owned input slots. Nonconflicting sequential offers have positive witnesses. An incomplete slot never acquires shared ownership. There are no management or grant-changing transitions within this slice. Use the conservative four-phase design in which every committing write invokes both endpoints, even when a bit repeats its value. Denial never asserts a data command. This holds the changed-cell optimization and immutable-name alternative outside the baseline composition so they can be compared separately.

For each bit `i`, the installed value and the port input rails must agree with the exact bound value. A legal endpoint state is one of the following:

| Endpoint state | Required behavior |
| --- | --- |
| Idle | Actual set and clear inputs are inactive. The last qualified bit is self-retaining and at the actual protected read-data inputs. Prior input, monitor, and receipt traffic is harmless. The receipt receiver is ready only after having consumed its own preceding return transition or completing initialization. |
| Installing | Exactly one selected physical input is asserted. The other cannot become active. The endpoint holds the commanded value and cannot rely on a future executor signal. The read generators are closed for authoritative access. |
| Driven and qualified | The active command has actually been accepted, the selected NAND feedback is sustained at the receiving gate, and actual read inputs have settled. The endpoint asserts one phase-owned receipt, holding it through holder acceptance of the current result. |
| Retiring | After protected result acceptance the holder orders release. The endpoint verifies current storage remains self-retaining and both command pins are back to inactive. It retires old drive/monitor consequences before returning the receipt. In a level-sensing implementation this includes a [prior low witness at the opposite release guard](Receiver-pin-sense-for-Y.md#alternating-polarities-can-skip-closure-on-a-monitor). The corresponding return is consumed at the same consequential receiver that consumed the positive receipt. |

Do not combine separate, independently delayed copies of receipts in opposite directions without a [fork coverage proof](Pair-holder-completion-join.md). The simplest paper model has one receive-and-retire state machine at each of `JX` and `JY`. That machine accepts a high in its current phase, observes the subsequent low at the same receiving boundary, and preserves an immutable indication of each completed step for the current local controller transition. An appropriately qualified stateful C-element is another possible implementation. The logic-level contract does not certify the gates that implement either receiver.

## Holder transition table

`R` is a surviving local protected result consumer. It records one exact attributed outcome and successor representation while its current phase owns the slot. Further delivery to an original executor is a separate response transport. Proof event numbers below are identities of occurrences in a history. The physical controller need not store an unbounded number if phase custody and old-traffic retirement enforce one-shot reuse.

| Holder move | Admission condition and next state |
| --- | --- |
| Acquire write | Accept one usable reservation only after every old current use across the shared image is closed. Consume a complete lane-bound slot once and retain its contents locally. This is the submitted operation. Capture uses the selected current predecessor. |
| Resolve | If the configured lane lacks `X|Y` authority, select `deny` and retain the old value. Otherwise select `commit` with the captured pair exactly. Install only on commit. No later signal may change the decision or substitute a target. |
| Qualify commit | Receive the current high from both actual endpoint receivers. Opposite controls still inactive and the effects self-retaining. Holding an unchanged expected wire value is evidence of data only after the actual current command acceptance, and is not a second submission. |
| Publish | R accepts one matching result from the retained phase. For commit the actual protected view equals the target. For deny no writer command was asserted and the protected view still equals the predecessor. This is the abstract resolution and publishes that view. Replaying R's previous level cannot do it. |
| Retire | Release actual endpoint commands after the committed result, wait for their terminal incoming receipts, and close the protected result slot's causal lifetime. Denial skips command release. Other offers can wait. A read or opposing writer enters only after the relevant closure in this baseline. |
| Read and close | Acquire one protected read reservation on the stable current view. Enable exactly the selected rail of each bit from that view. Keep storage fixed until the port receives one complete pair under the read identity and the used rails' two directions are consumed at the actual receivers. Inactive rails were never enabled. Late response delivery can refer to the protected capture cut. Retire all uses that still require live authority before a conflicting write. |

The [read/write handoff](Protected-read-write-handoff.md) separates the MUTEX's grant source from the effective reservation. The holder releases after actual port/command closure, regardless of which source saw a grant first. A stalled read after a protected copy can continue independently if the copy slot has its own lifetime. The basic comparison needs only a local surviving capture/retire interface. Requesters do not own release. Port guards may refuse temporarily during all intermediate moves. There is no deadline, winner requirement under unresolved contention, or permission to infer that silence releases a resource.

## Safety and positive traversal

Induct on holder releases with initial protected `00` and all old routes inactive.

1. Before capture the idle conditions give coherent predecessor and unambiguous permission. Acquisition keeps old uses from observing in-place installation and owns one actual cause. Any distinct occurrence waits.
2. A commit can install either bit first. The output rails may be in transition behind the closed guard. Each actual high certifies its own storage feedback and its port inputs for the bound target. Denial leaves the image untouched. The successor and outcome at R are therefore exact. No reader may accept the intermediate state.
3. NAND feedback qualification guarantees command withdrawal preserves the bit under the declared stable-gate behavior. Each corresponding receipt low comes after command/monitor closure with no old reassertion. The guard and R slot have separate retirement. Releasing restores the initial invariant with the new image.
4. In a read the captured complete word comes from the same held current image. The routed enable proof excludes inactive-rail pulses. Observing the actual active output's return while its data was held proves generator release and consumes the old rail. Both bits stay stable throughout this capture. A delayed historical snapshot has the read's earlier valid meaning.

For a positive schedule deliver one complete offer, complete any previously admitted use, give it the reservation and deliver the finite endpoint, receipt and result moves in order. The read generators stay disabled until protected publication and later deliberate read acquisition, so they cannot be required to seed prepublication settling. An incompletely offered lane contributes no request to this schedule. Executor absence after capture removes no required move. A sequence including repeated `pair(3)` and explicit denial has one R act per submitted occurrence even if no distinguishable physical state value changes. These are constructive schedules in the digital model. They assume that the actual component can reach the qualified states. A physical claim needs a realization of every supplied sub-contract.

### A trace invariant for the actual join

For prefixes of the committing portion of a trace, let `C` count retained commit decisions, `P` count protected publications, and `H_i,L_i` count high and subsequent low accepts at endpoint i's actual holder receiver. Exclude denials from these counts and check their separate result path. The transition table implies, at every prefix,

```text
L_i ≤ P ≤ H_i ≤ C ≤ L_i + 1   for each i in {X,Y}.
```

Each high is owned by one decision and must precede its publication. Its low follows publication, and no new decision starts while a prior low is missing. This inductively preserves the bounds from all zero. In a new decision waiting for its high, `C−H_i=1` forces `H_i=L_i=C−1` at that receiver. A prior high with a pending withdrawal cannot serve this new phase. The differences fit finite local stage state. There is no need to implement the counts as unbounded registers. This is a check on *received effects*, so producer or copied detector transitions substituted for actual `H_i,L_i` can pass the numerical check while failing the intended contract. Counts alone also do not reject attribution to the wrong captured request. A later independent proof target should bind these inequalities to the actual receiver transition and phase identity, then prove the exact `R` trace equivalence for the proposed controller.

## Assumptions still requiring realization

| Premise | Candidate source or remaining target |
| --- | --- |
| Actual Y settles and retains before release | NAND pin-level network and [receiver-sense](Receiver-pin-sense-for-Y.md) candidate. Need real sensing/load thresholds and gate stability through withdrawal. Timed direct control trades this for a qualified pulse. |
| Consequential receipt consumes one high and corresponding low | Bind actual J receivers and their control phase, including polarity and no pending onset. A stateful-cell or protected per-input receiver implementation is still open. |
| Old read can no longer cause live use | One-hot routed output and protected capture/retire. Need exact physical decoder, nonbypassable reader path and slot lifecycle. |
| Real read/write reservation | Published MUTEX or pre-serialized protected input. Need selected implementation/envelope for independent contenders and grant transport. |
| Trusted initialization and survival | Established actual gates, known coherent rights/data, and protected controller and result path survive executor loss. No power-loss restoration is implied. |

**Assurance and status.** The composition is a paper refinement of the scoped catalog, with explicit abstract component contracts. It is useful for selecting the smallest implementation proof target and fault controls. No gate netlist, simulator, physical run or independent formal verification was produced. The [NAND leaf plan](NAND-Y-discriminator-plan.md) remains the first admission target once the actual sense/release route and envelope are fixed.
