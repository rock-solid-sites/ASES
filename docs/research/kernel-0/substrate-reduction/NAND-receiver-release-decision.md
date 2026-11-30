---
title: Receiver-qualified release for the NAND Y endpoint
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Destination-acknowledged-pair-holder.md
  - docs/research/kernel-0/substrate-reduction/Pair-holder-completion-join.md
  - docs/research/kernel-0/substrate-reduction/Protected-pair-port-retirement.md
  - docs/research/kernel-0/substrate-reduction/Timing-obligations.md
related_documents:
  - docs/research/kernel-0/substrate-reduction/Local-phase-discriminator.md
last_updated: 2026-11-30
---

# Receiver-qualified release for the NAND Y endpoint

**Disposition — select the causal feedback contract; no physical sensor is qualified.** For the oscillator-free NAND leaf, release should depend on a phase-owned stateful witness of both actual sustaining-feedback receiver pins, with the protected read-port inputs and completion receipt handled as separate obligations. A pair of independently reused polarity flags is insufficient. Directional timing remains a valid alternative only with full bounds for the exact receiving paths. The guarded `74HC74D`/`LTC6993` design is a different, timed-macro profile and is not selected for the NAND leaf.

This selects an interface contract under the stable-gate, one-hot, ordered-event assumptions below. It does not select or qualify a comparator, C-element circuit, board or measurement fixture. The preparation at [PR #143 head `96214ba`](https://github.com/rock-solid-sites/ASES/blob/96214ba075c96c02e3e9158b49e069bb941ad884/docs/research/kernel-0/substrate-reduction/Receiver-pin-sense-for-Y.md) remains a draft, provisional source. Its transcribed source receipts are used as scoped evidence, not represented as independently validated observations.

## The receiver cut and the freshness witness

The storage cell has `Q = NAND(S_n,b_u)` at gate U and `B = NAND(C_n,q_v)` at gate V. The consequential feedback inputs are `b_u` at U pin 2 and `q_v` at V pin 5. The separate protected read port consumes `q_p` and `b_p` at P pins 1 and 4. A detector at Q or B's producer, or before an inserted branch delay, cannot certify the corresponding storage input.

For a set, the command is held low at U pin 1 while V's clear input remains inactive. In the stable-gate model the ordered events are:

```text
S_n↓@U1 → Q↑ → q_v↑@V5 → B↓ → b_u↓@U2
```

The P branches `q_p↑@P1` and `b_p↓@P4` leave Q and B independently. Neither port event implies the sustaining `b_u↓`, and the feedback witness does not imply either P event. Set release therefore has two distinct gates: the sustaining-feedback witness for retention and both P inputs for a subsequent protected read/publication.

Use the qualified stable feedback code `(q_v,b_u)=(Y,1−Y)` as the inputs to one initialized, stateful witness `W`, with logical inputs `q_v` and `¬b_u`. Its transition rule is:

```text
W := 1 when (q_v, ¬b_u) = (1,1)
W := 0 when (q_v, ¬b_u) = (0,0)
otherwise hold W
```

During a set the receiver sequence is `(0,0) → (1,0) → (1,1)`, so `W` cannot rise until the new low sustaining level has reached U pin 2 and the new high has reached V pin 5. During a clear it is `(1,1) → (1,0) → (0,0)`, so `W` cannot fall until both current feedback levels have arrived. Independent delays on the two sensor branches can change which mixed state appears first; they cannot make the stateful witness accept that mixed state. This is a hand derivation from the stated transition rule, not a physical C-element qualification.

For retention in one isolated set, the necessary new receiver cut is only `b_u↓@U2`; for one isolated clear it is only `q_v↓@V5`, together with fresh command acceptance and the held-input assumptions. The second sensed pin in `W` is selected to carry a stateful cross-polarity freshness witness across phase reuse, not because either individual retention proof needs both feedback pins. A polarity-specific marker with its own proven opposite-phase retirement could satisfy the same single-phase cut. No minimum physical sensor count is claimed.

The single-witness choice addresses the prepared `0→1→0→1` counterhistory. Two separate flags can leave an old `lowU` assertion at the release guard while the clear has settled and a later set begins. A current-looking flag then authorizes release before the new `b_u↓`. A stateful witness avoids combining two independently reusable stale polarities only if its own input paths are ordered, its old state is consumed and retired at the actual guard, and one phase owns each transition. Merely wiring two level flags into an unqualified gate does not meet this contract.

## Finite phase and receipt obligation

For each endpoint `i`, retain one phase at a time with finite stages `Idle`, `Installing`, `Qualified`, and `Retiring`:

| Stage | Required receiver facts and transition |
| --- | --- |
| `Idle` | Both actual storage controls are inactive; the previous `J_i` return-low has been consumed; `W` agrees with the last qualified value; no prior contradictory effect can still change the cell. |
| `Installing` | One phase-owned command is accepted at its actual storage pin while the opposite command stays inactive. Hold the selected command. Denial issues no data command. |
| `Qualified` | The current command acceptance is known; `W` at the actual release guard equals the target; both actual P inputs equal the target if they will be read; the phase-owned `E_i` high is accepted at `J_i`. Hold the command through protected result acceptance. |
| `Retiring` | After publication, release the actual command. Observe its inactive level, retire the old witness/monitor consequences, then send `E_i` low and consume that low at the same `J_i` receiver. Do not admit the next opposite phase before this return is consumed. |

The holder retains the captured request/result identity across these stages. At the actual join receivers, let `C` be committing decisions, `P` protected publications, and `H_i`/`L_i` the accepted receipt highs and their corresponding return lows. The finite receiver-state proof target is:

```text
L_i ≤ P ≤ H_i ≤ C ≤ L_i + 1    for each endpoint i
```

Each difference is only zero or one in an admitted phase, so the implementation needs finite stage state, not unbounded counters. The invariant must be bound to the actual `J_i` receivers and captured phase identity; producer transitions or copied monitor flags are not substitutes. Denials remain a separate no-write result path.

A same-value offer has no new feedback transition. The already settled `W` may supply its data condition only while the idle/no-old-effect invariant remains true. A fresh command/request acceptance at the actual endpoint and the retained current phase identity must still supply the new occurrence; equality at `W` cannot count a second submission. The P inputs remain necessary for any read, and the `E_i` high/low lifecycle remains necessary for reuse.

## Why the alternatives are not selected

| Candidate | Exact condition it would need | Current decision |
| --- | --- | --- |
| Directional relative timing | For every allowed corner `ω`, `infω[d_release(ω) − d_feedback(ω) − m(ω)] ≥ 0` at the actual receiving pins. Set compares `b_u↓@U2` with `S_n↑@U1`; clear separately compares `q_v↓@V5` with `C_n↑@V4`. Read-enable/data and `J_i` retirement need their own bounds. | Do not substitute source order, a nearby probe, a typical delay, or one paired trace for these bounds. No exact topology or interval set is supplied. Reconsider if a candidate supplies all direction-specific bounds. |
| Guarded direct-control macro | `74HC74D` direct-input low pulse width at the actual pin, mutual exclusion at both control pins, readiness/inhibit and explicit initialization, plus the same port and receipt retirement. The cited HC74 minimum is 20 ns at 4.5 V under its stated −40 °C to +85 °C conditions. | Viable only as a separately characterized timed macro. The proposed `LTC6993IS6-1` arithmetic gives a conditional 1.8612 µs minimum at the timer output, not at the HC74 pin; path skew and actual input levels still need qualification. Both timer outputs are low during startup, so unguarded wiring can assert both HC74 controls. It uses a local timed oscillator and does not realize the selected NAND feedback contract. |

Relative timing can replace causal feedback only by restricting the harmful interleaving with a proven finite envelope. If feedback and release paths may vary independently without a finite bound, any finite noncausal guard can be overtaken by delaying the feedback past the guard. The causal witness has the smaller digital ordering assumption but moves trust to sensing correspondence, stateful witness behavior and retirement.

## Physical sensing gate

The prepared `Receiver-pin-sense-for-Y.md` calculates comparator thresholds from the cited HC00 output/input regions at 4.5 V: `O_L=0.33 V`, `L=1.35 V`, `H=3.15 V`, and `O_H=3.84 V`. Midpoint choices `l=0.84 V` and `h=3.495 V` leave aggregate strict error budgets below `0.51 V` and `0.345 V` respectively. These include reference error, threshold displacement/hysteresis, pin-to-sense voltage difference, supply offset and noise over the acceptance window. The actual HC00 output must still meet its region under the sensor and probe load, and the receiver input slew must remain within the datasheet envelope.

The prepared TLV7012 receipt gives offset/hysteresis figures at half-supply common mode. A narrow read of the current TI Rev. F data sheet confirms that the device family advertises rail-to-rail common-mode input, but that feature alone does not transfer the half-supply accuracy figures to crossings near 0.84 V and 3.495 V on a 4.5 V supply. The proposed comparator is therefore **not selected**. The exact common-mode accuracy/hysteresis envelope, reference/divider error, phase-latch logic compatibility, input loading, noise, startup and stability through release remain unqualified. A different device can be considered only against the same inequalities and specified operating envelope.

## Smallest prospective discriminator

No device, simulation or experiment was run for this report. The first admitted discriminator should keep the prepared leaf and protected consumer fixed and vary only one sustaining-feedback branch:

1. Use the proposed single channel of a `74HC157D` interposer on the set feedback branch, selecting a known old high and then the live B source. Keep all readers closed. Verify at U pin 2 that the feedback remains high after B has fallen while the P inputs already show the requested set value. A matched base profile uses the same interposer and load while selecting the live branch throughout.
2. In the negative control, a deliberately weakened controller releases `S_n` from producer/port evidence; record whether Q can fall while `b_u` remains high. In the candidate positive, release stays blocked until the actual receiver-qualified stateful witness reaches the release guard, then release S and require retained Y. Mirror the pin roles and trace for clear; set evidence does not qualify clear.
3. Only if the phase implementation is still ambiguous, run the already prepared `0→1→0→1` stale-witness control: hold the first `lowU` withdrawal at the actual guard through the clear, and require the final set to wait for retirement and a fresh witness. In the following pair-level qualification, also record both P inputs, command pins, `E_Y`, `J_Y`, and one correctly attributed protected read. A successful leaf retention case alone does not qualify the complete pair.

The result is inconclusive if the interposer injects a pulse, changes the receiver threshold/load envelope, cannot distinguish the actual pin from a probe copy, or lets a test script—not the candidate receiver—control release. The mux is a proposed delay-control fixture, not a substitute for the candidate controller. The physical fixture, sense circuit, safe operating envelope and experiment admission must be frozen separately before this discriminator runs.

## Assurance and limits

**Basis:** the set/clear event order, stale-flag trace, relative-timing inequality and finite receipt invariant are source-level deductions from the exact pinned candidate reports and declared event model. TI/Nexperia component values are conditional datasheet facts as transcribed in the prepared receipts; the TI Rev. F common-mode feature was also read directly. **Confidence:** high for the conditional ordering result; low/unresolved for any physical realization. **Cheapest falsifier:** delay the sustaining input while port data is ready and see whether the actual candidate releases early, then repeat under the opposite polarity and old-witness-retirement control.

**What was not tested:** comparator/C-element selection or calibration, gate stability under loaded electrical conditions, timing intervals, a board/netlist, fixture behavior, positive hardware retention, simulation, proof replay, or whole-pair publication. The preparation source PR is still draft and its empirical status is unchanged. No physical experiment, proof run or model delegation is authorized by this report.
