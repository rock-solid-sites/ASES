---
title: Feedback-qualified Y storage for the reusable pair holder
version: 0.2.0
program: EDASES
layer: Research
document_type: Research Report
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Destination-acknowledged-pair-holder.md
  - docs/research/kernel-0/substrate-reduction/Local-phase-discriminator.md
last_updated: 2026-11-30
---

# Feedback-qualified Y storage for the reusable pair holder

For a cross-coupled NAND Y cell, observing the intended value at the protected read input does not establish that the cell will retain that value when the write command is withdrawn. The decisive additional observation is the sustaining feedback at the *receiving gate input*. On a set this is the low complement arriving at the gate whose set input will be released. On a clear it is the low true rail arriving at the opposite gate. Acknowledging that arrival while the command is still held suffices in the stable-gate model below. An opaque direct-set/reset part can implement the same transition interface with a certified command width instead. Those alternatives make distinct physical assumptions.

## A pin-level candidate

Use two gates of one Nexperia `74HC00D` for Y. The following net names refer to actual input pins where a fork matters. `P` is a separate `74HC00D` output-port package. X has its own mirrored path. The phase controller and the protected receiving port are explicit interfaces with obligations below. This is a proposed wiring fragment, without a complete board or controller netlist. [74HC00 Rev. 11, pinning and function tables](https://assets.nexperia.com/documents/data-sheet/74HC_HCT00.pdf)

| Signal | Source and consequential destination |
| --- | --- |
| Active-low set `S_n` | Phase controller → storage package pin 1 (gate U). |
| Active-low clear `C_n` | Phase controller → storage package pin 4 (gate V). |
| `Q` | U output pin 3 → V feedback pin 5 (`q_v`) and P read-data pin 1 (`q_p`). |
| `B` | V output pin 6 → U feedback pin 2 (`b_u`) and P read-data pin 4 (`b_p`). |
| `readEnable` | The protected observation controller → P gate-enable pins 2 and 5. |
| Encoded Y at the port | P pins 3 and 6 carry active-low one and zero rails. Both high is spacer. The protected sink consumes the rail pair only under its admitted read handshake. |
| `E_Y → JY` | A phase-owned completion cell → Y input of the holder's publication join. Acknowledgement generation needs actual pin evidence from storage and the P data inputs. An output-adjacent copy of a fork is a different observation. |

The storage equations are `Q = NAND(S_n,b_u)` and `B = NAND(C_n,q_v)`. Start with a protected completed initialization, settled complementary rails at all the listed inputs, both controls high, and no earlier command or data transition in flight. For a committing phase the holder drives exactly one control low at the storage pins while the other remains high, including across consecutive opposite writes. It can hold that control indefinitely in this digital model. X bits and authorization remain as in the [pair-holder comparison](Destination-acknowledged-pair-holder.md). Competing writes and arbitrary readers of storage pins are outside this fragment.

Each gate responds to stable input with its Boolean output after an independent finite delay. Every listed wire branch is ordered and reliable, with independently variable propagation. Once the input conditions below hold, there is no pending contradictory gate output. This assumes ordinary stable-gate behavior for a circuit whose enabled gate transitions remain enabled until they occur. It does not infer threshold, inertial, metastability or load bounds from the Boolean NAND table. A read input can remain on its prior value after the matching gate-output or feedback branch has moved. A test instrument that measures the pin does not itself supply the controller's trusted observation. [Sparsø, §2.2 and §§2.5.1–2.5.2](https://orbit.dtu.dk/en/publications/introduction-to-asynchronous-circuit-design/)

## Set and clear with causal feedback

Take an actual change from Y=0 to Y=1. The only initial effect of `S_n↓` at U while `C_n=1` at V is `Q↑`. Arrival `q_v↑` enables `B↓`. Its arrival `b_u↓` is masked by `S_n=0` and enables no opposing transition. Now U remains high when `S_n↑`, since `b_u=0` forces its NAND high. V remains low since `C_n=1` and `q_v=1`. Both cones have reached and retain the new fixed point. In this argument `B↓` at its producer precedes the necessary observation `b_u↓`. Observing production alone yields no bound on the gap. The clear case exchanges U and V, so `C_n↑` is safe after `q_v↓` with `S_n=1` and `b_u=1`.

For set, the full settlement cut additionally requires `q_p=1,b_p=0` at P. For clear it requires `q_p=0,b_p=1`. A phase-owned detector that has also seen the selected command at its actual storage pin may then assert `E_Y`. This works even when the requested value equals the old bit, since the settled equality is already true and the new local request supplies its own occurrence. When the holder releases the command, require its high at the storage pin and retire the detector's consequential phase state before sending `E_Y↓`. Treat the opposite command as disabled until that low reaches `JY` after this phase's observed high. These dependencies preserve the inductive idle condition. If an unchanged endpoint is bypassed, the controller still needs a fresh captured result and a proof that the unchanged path stays closed to old writes. Denial uses the separate no-write path.

### Exact event orders in the isolated held set

With the command held at U, the six positive propagation events are `Q↑`, `q_v↑`, `q_p↑`, `B↓`, `b_u↓`, `b_p↓`. In the fixed wire model their only edges are `Q↑→q_v↑→B↓`, `Q↑→q_p↑`, and `B↓→{b_u↓,b_p↓}`. The port's high-going Q input can arrive anywhere after the launch, and the two B branches can arrive in either order. After the mandatory first `Q↑`, there are two orders of the tail of the feedback chain and five positions for `q_p↑` relative to its four events, so there are ten complete propagation orders. This is a hand derivation under independent ordered branches. Every order has the same monotone behavior because S stays low and C stays high. No transition back to the old storage values is enabled along those prefixes. Clear has the mirrored correlation.

For retention there is only one new receiving-feedback event that directly guards withdrawal in each polarity. For the set, `b_u↓` entails that Q, its feedback arrival, and the B launch have occurred in this model. A separate wait for each of those three earlier events adds no information. The P-port readiness events `q_p↑,b_p↓` have no such causal implication to `b_u↓`. They remain necessary when the next consequential use is the port. Holding the command until feedback arrives is sufficient to suppress the raw transient. A different design could permit a transient behind permanent exclusion and verify the desired stable fixed point *after* release before publishing. This requires qualified actual feedback, exact destination state, and exclusion of pending opposite events, plus a positive route to the target after premature release. A single later-looking value sample does not establish those conditions, and a successful case does not prove the early release policy recovers every allowed branch order.

The observation controller only opens the pair port after both read-input pairs are settled, and the admitted read handshake makes a result from both legal codewords. It closes and retires the previous port transaction before any next installation. A delayed rise on the read-enable fork can affect availability, so the consumer must wait for the actual legal rails. A delayed fall on a branch can affect safety unless the next install waits for the relevant consumer's retirement or that branch can no longer cause a read. The raw port pins do not provide isolation or a complete outcome protocol.

### Why both observations matter

1. Hold `b_u=1` at U after `B↓` and after both port inputs have received the intended set value. If the holder releases `S_n` on the port evidence alone, U sees two high inputs and can produce `Q↓` before its sustaining low arrives. That fall can propagate to the port after a legitimate-looking publication. The trace needs only one delayed feedback branch and no fabricated edge. The mirror trace holds `q_v=1` during early clear release.
2. Hold `q_p=0` and `b_p=1` after the set has become self-retaining. A detector on feedback alone cannot distinguish this prefix from a settled port. Opening can deliver old Y alongside new X. Waiting until both inputs of the consequential read reach their intended values closes this branch. The peer existence of an early feedback-based completion does not certify that port.
3. Hold `JY` high after `E_Y↓` despite both storage controls physically returning high. A source-only rearm permits precisely the two-offer stale-join history in the previous checkpoint. Acknowledging the storage release and acknowledging receipt retirement are different causal steps.

If the monitor and a relevant storage input are themselves separate sinks, a monitor's early indication is consistent with the first trace. Either sense within the protected receiving element, use an acknowledged transition from that element, or specify and characterize the direction of the path inequality needed for the monitor to cover the input. A named observer elsewhere on the net supplies no such evidence. This is the local reason an isochronic-fork claim must identify the particular unacknowledged sink and hazard. [Martin, *The Limitations to Delay-Insensitivity in Asynchronous Circuits*](https://resolver.caltech.edu/CaltechCSTR:1990.cs-tr-90-02)

## Packaged direct-set/reset comparator

Use section 1 of `74HC74D` as the alternative Y cell, with D and CP fixed low. `1SD` pin 4 and `1RD` pin 1 replace `S_n,C_n`. `1Q` pin 5 and its complement pin 6 go to the same P read-input pins. The device table specifies the set and clear outcomes and shows both outputs high when both direct controls are low. The datasheet requires a minimum low direct-input pulse of 20 ns at 4.5 V over −40 °C to +85 °C under the stated conditions. A local command-width guarantee at the actual pin is required for this comparator. A same-value write shows why this width does not follow from observing the expected Q values. An ordinary unqualified delay component can under-run the bound at a corner. The CP recovery-to-edge rule is irrelevant while CP is held constant. The port observation, mutual exclusion of actual control pins, and `JY` retirement remain the same. [74HC74 Rev. 9, tables 2–4 and 8, Fig. 6](https://assets.nexperia.com/documents/data-sheet/74HC_HCT74.pdf)

| Premise | Exposed NAND feedback | Packaged direct control |
| --- | --- | --- |
| Periodic clock or global edge | Absent from the proposed path. | Absent with CP static. |
| Fixed guard time for retention | Replaced by a causal feedback condition in the stable-gate model. | Required at the control pin under the component specification. |
| Data/read skew | Requires coverage at P, independent of retention evidence. | Same. No bundled-data shortcut from the macro output. |
| Old command or receipt exclusion | Active-low controls mutually exclusive at the cells. Old feedback/control events and `JY` retire under the phase protocol. | Actual control pins mutually exclusive and released. `JY` retirement still required. |
| Physical validation | Requires receiver-qualified feedback sensing, reliable stable gate behavior and a protected port. | Requires characterized width, loading and levels plus qualified port/receipt sensing. |

**Discriminator to prepare.** Preserve `S_n`, `q_v`, `b_u`, `q_p/b_p`, `JY` and accepted Y read traces in the NAND fragment. The shortest additional negative control delays only the sustaining feedback after the port sees the intended value, then releases set early in the weakened candidate. An admitted positive case waits for the receiving feedback before release and must retain Y across release and a protected read. For the direct-control comparator probe actual `1SD/1RD` pulse widths and the two read inputs. Pair a same-value positive control at the specified width with a deliberately shortened pulse case classified as outside the guaranteed envelope. A successful short pulse would not remove the datasheet condition. The feedback and port delays must be independently controllable for the comparison to have evidentiary value.

**Assurance and status.** The pins and command-width premise come from the cited data sheets. The conditional set/clear, delayed-feedback and delayed-port deductions use the declared gate/wire model. A concrete controller, receiver-qualified monitor, protection circuit, electrical probing method, safe fault-injection points, and exact envelope remain open. Physical and simulation execution remain blocked for admission. No candidate test was executed.
