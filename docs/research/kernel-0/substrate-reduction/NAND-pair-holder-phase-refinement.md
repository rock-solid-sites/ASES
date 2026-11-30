---
title: Phase ownership at the NAND pair holder and its receivers
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/NAND-receiver-release-decision.md
  - docs/research/kernel-0/substrate-reduction/Destination-acknowledged-pair-holder.md
related_documents:
  - docs/research/kernel-0/substrate-reduction/Timing-obligations.md
last_updated: 2026-11-30
---

# Phase ownership at the NAND pair holder and its receivers

The pair holder's receipt counts follow from a finite receiver protocol. The protocol needs custody of the captured operation at the result consumer and distinct evidence that the old result, command, witness and read traffic have lost their ability to affect storage or deliver a result under the next operation. A same-value commit can reuse settled data while earning a fresh command acceptance and a fresh result.

This is a conditional event-model refinement of the [NAND holder control contract](https://github.com/rock-solid-sites/ASES/blob/96214ba075c96c02e3e9158b49e069bb941ad884/docs/research/kernel-0/substrate-reduction/NAND-pair-holder-control-contract.md) and [receiver release decision](NAND-receiver-release-decision.md). PR #143 at `96214ba075c96c02e3e9158b49e069bb941ad884` supplies provisional source. The scope is one surviving local holder, one admitted use, a fixed independent-profile pair authority rule and a coherent initial pair. A complete, authenticated offer may be selected once. Incomplete offers and further delivery to an executor confer no current authority. Physical realization must discharge the receiver contracts below.

## Bind receipt progress to occupied state

Use one protected operation slot, retaining lane, offered pair and exact outcome ownership. Reserve the slot before the decision. Hold its contents until local closure or transfer to a separately owned result slot. Use `a` for the capture occurrence in the proof. The occurrence label is a history variable. The implementation can reuse a finite slot when its old effects are terminal.

| Event at the consequential receiver | Admission and effect |
| --- | --- |
| Capture `a` | Previous exclusive use is closed. Consume a complete offer and freeze its lane, target and currently published predecessor. Select exactly one commit or denial according to the fixed rule. On commit enroll both endpoints in this slot. On denial leave both outside the command and receipt path. |
| Current command accept for endpoint `i` | The appropriate control arrives at the actual input after previous actual inactivity. Its opposite stays inactive. Keep that drive owned by this slot. Accept the occurrence through the active endpoint controller. An old level at a monitor is insufficient. |
| `H_i(a)` | At the actual `J_i` receiver in its awaiting-high state, consume this slot's single receipt assertion. Its producer may assert only after current command acceptance, sustaining feedback at the guard and qualified actual read inputs. Preserve the consumed high locally until publication. |
| `P(a)` | The protected consumer `R` accepts one exact result for the occupied slot. Require both consumed highs for commit and the immutable denial decision plus absence of commands for denial. The data at any input used by `R` must correspond to the exact successor for that slot. Acceptance atomically seals the result against replay and selection of any other payload in the same slot. |
| `L_i(a)` | Only after that commit's publication, consume the corresponding receipt return at the same actual `J_i` receiver. The producer sends it after actual command inactivity, retained storage and closure of old endpoint/witness consequences. A low seen before the current high, or before the endpoint's closure, supplies no retirement. |
| Free the holder | After both actual returns for a commit and independent result closure. A denial requires its own result closure and neither endpoint receipt. For a read, close the actual port and any live-use dependency before giving the reservation back. |

Terminal closure means that every old event capable of reaching a consequential receiver has been consumed, or has become permanently ineffective under the protected route. A slot index can support attribution only in conjunction with that closure. A delayed observer of the same index can outlive its allocator's copy. For an untagged return path, the simple sufficient contract is one ordered assertion and one ordered withdrawal per occurrence, no other edges, and actual receiver consumption of both. If the holder uses another decision input downstream of `J_i`, include that consequential path in closure or export a protected local state transition instead of an independently delayed copy.

## Prefix proof and a finite check

Write the triple `(C−L_i,H_i−L_i,P−L_i)` at each actual receipt receiver, where `C,H_i,L_i,P` count only committing events in a trace prefix.

| Local position | Triple |
| --- | --- |
| Idle, or its own low has retired after publication | `(0,0,0)` |
| Current commit waiting for its high | `(1,0,0)` |
| High consumed, current result pending | `(1,1,0)` |
| Result accepted, current low pending | `(1,1,1)` |

From zero, a commit can start only after both receivers and the result path from the prior use have closed. It moves both to `(1,0,0)`. Each high advances its own triple once. Publication moves both to `(1,1,1)` only after both highs. Each low independently returns its own triple to zero. Denial, read and transport events preserve the triples. This proves `L_i ≤ P ≤ H_i ≤ C ≤ L_i+1` in every prefix. A local zero while the other receiver still owes a low cannot authorize a new decision. The product of the two receiver states, the occupied holder and `R`'s acceptance state suffice to express this restriction without implementing the counters.

**Trace refinement.** Keep the projected current pair equal to the latest accepted committing result, with the supplied initial pair before the first result. During a partial installation that projected pair is a reference state. The live read port cannot accept while the writer owns the reservation. Each commit's `P(a)` changes the projected pair to the exact captured target, and each denial's `P(a)` leaves it at the predecessor. Between published commit and holder release, withdrawal preserves both bits by the endpoint retention premise. Before an admitted read, the installed image and actual P data are therefore coherent. The selected routed rail for each bit belongs to that read's captured value. Freeze the two bits until a whole pair is accepted under the same read identity and the port closes, or until a protected snapshot severs the remaining dependency on live data. A later snapshot delivery refers to its capture cut. Erasing internal moves yields a prefix of the serial reference history with at most one accepted result per captured occurrence.

Positive traversal is a separate claim. For a finite sequential list of admitted offers, each isolated operation has a schedule if its owned endpoint, receiver and result moves can complete in finite time. The baseline uses settlement at actual P **inputs** while external reads stay closed. A guard waiting for P outputs behind that same closed read would remove the schedule. After capture no further executor signal is needed if the holder and its protected consumer survive. This proves existence of a schedule under the stated component progress assumptions. It gives no deadline or success while a necessary protected resource cannot complete.

## Where level equality is safe

For each changed Y command, the previous accepted target at the actual W guard gives the initial opposite value. Each of the two qualified sensor paths has one ordered current transition from that value. The stateful witness holds on disagreement and its new value can reach the guard only after both destination-side sensor inputs certify the new phase. Thus a prior polarity cannot furnish the current guard's qualification. As with the receipt receiver, this argument assumes no extra pending excursion can re-enter after closure. A stable Boolean expression or a quiet source does not establish the transition rule. If sensing is three-valued, an unqualified feedback voltage supplies neither polarity. In particular, “high not detected” on `b_u` cannot supply the qualified-low interpretation of `¬b_u`.

For a same-value commit, the old continuously settled W and P levels may supply data under the restored idle invariant. Freshness comes from the current capture, command arrival and receipt lifecycle. Two consecutive copies of the same authorized offer therefore produce two locally accepted results even though the bit levels never change. A denied offer with the same target has its own exact denial result and no command or receipt. Retiring the endpoint channels alone does not retire the result consumer.

### When one accepted W transition also closes its transport

At one actual W guard, start from a qualified value and empty sensor and W paths. Let each value-changing command emit exactly one qualified transition on each sensor path. The stateful cell emits once after both have arrived, and its guard receives that one transition. By then all three paths have delivered the last event permitted for this change. Hold the new input levels through command withdrawal and initialize the next phase from the guard's accepted value. Induction gives one accepted W transition per value-changing command and none for a stutter or denial. No separate neutral round trip on the value-bearing W path is needed in this model. The command and `J_i` still require their own return, and a packet that can reassert an old W polarity after withdrawal violates the premise.

This simplification applies only to the guard that actually consumed W. If `W` also feeds another independently delayed readiness input, consuming W at the release guard leaves that second branch unresolved. Starting from 0, take a set whose W high reaches both guards. Then clear and deliver its W low only to the release guard. If that sole observation rearms a readiness guard using the second branch, the next set sees a stale 1 there while its current sustaining feedback is delayed. Either include the second branch in phase closure or make its readiness a projection of the accepted guard state with a protected receipt. A fork that cannot affect any decision or write is outside this obligation. This fixes the observable distinction between retirement of the single selected W path and a claim that all copies have retired.

## Short counterexamples for the guard mapping

| Omitted condition | Counterprefix and decision |
| --- | --- |
| `R` accepts the current occurrence under a new local reservation | Complete stutter A. Let its result-valid consequence remain at the actual consumer while retiring both endpoint receipts. Capture equal stutter B, deliver both fresh endpoint highs and let the consumer treat A's still visible valid result as B's new acceptance. The projected payload and all receipt counts can be correct while B has no new result event tied to it. Require `R` to consume under fresh custody after old consequences are closed. An immutable copy of A can survive if its route is isolated from B's acceptance. |
| Same-value command arrival precedes a fresh high | In the all-endpoint baseline, delay B's actual active command while W and both P inputs already equal B's target. An acknowledgement from equality can reach `J_i` and preserve every count before B's command occurs. A changed-cell protocol may omit the command through a separately proved no-write guard. It cannot treat equality as an actual command acceptance. |
| Receipt retirement certifies real drive closure | After publishing a set, allow a low to reach `J_Y` while the old set control still remains active at U. Start clear after both counted lows. The legal count triples coexist with simultaneous active set and clear at the storage inputs. Bind low production to actual inactivity and terminal old drive. |
| Read generator remains phase-owned to closure | If both rails were enabled for read A, a spacer after the active rail withdraws gives no evidence about the dormant generator. A later write can activate it and its delayed output can reach a newly armed read B. Route exactly one enable and keep the data fixed through actual receiver withdrawal, or prove closure at both actual enable sinks. See the [pinned protected-port counterexample](https://github.com/rock-solid-sites/ASES/blob/96214ba075c96c02e3e9158b49e069bb941ad884/docs/research/kernel-0/substrate-reduction/Protected-pair-port-retirement.md). |

The first two controls should use distinguishable occurrence labels in the trace record while keeping the observable payload equal. A result-only comparison misses exactly the failure being tested. The cheapest falsifier at a proposed controller is to withhold the new actual command or result acceptance, deliver all other allowed current events, and see if the corresponding current receipt or result can proceed through a guard. Also supply the withheld event through its legitimate path and require the correct positive outcome. For the result proof, identify the actual `R` route that consumes or permanently isolates A. An upstream indication that its old valid signal was lowered does not by itself establish that cut.

**Assurance.** The finite state and trace arguments are hand derivations. Confidence is high under single protected custody, ordered one-shot transports, qualified retention and actual sink closure. The source does not establish that a particular controller can implement these contracts. The next proof obligation is to map the rules to exact candidate output, receiving and closure transitions for `R`, `J_X`, `J_Y`, W and the read port. A sensor/cell and fixture for physical qualification remain open. No hardware, simulation, remote proof execution or delegated review was used.
