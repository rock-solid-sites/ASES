---
title: Threshold feedback at the NAND command observer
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
  - docs/research/kernel-0/substrate-reduction/NAND-receiver-release-decision.md
last_updated: 2026-11-30
---

# Threshold feedback at the NAND command observer

A single comparator with wide external hysteresis has two useful settled thresholds, but those thresholds depend on the previous output reaching the actual reference input. That extra feedback path can issue an early inactive receipt. Two comparators with fixed references and small local hysteresis preserve their separate threshold regions even if that local feedback settles late. They still need a qualified stateful receiver and a physical stability proof.

The starting voltage envelope is the [prepared HC00 window](NAND-receiver-release-decision.md#physical-sensing-gate) at 4.5 V under the stated load and temperature conditions. Guaranteed driven low reaches at most `0.33 V`, valid input low extends through `1.35 V`, valid input high starts at `3.15 V`, and guaranteed driven high is at least `3.84 V`. Use falling and rising nominal thresholds of `0.84 V` and `3.495 V` to split those low and high margins. These are distinct from the voltage of a comparator output or a logic receiver's actual switching threshold.

## A wide hysteresis shortcut moves the receiving cut

Consider one inverting comparator with the actual command pin connected to IN− and its output `a` fed through a divider to IN+. With a 5 V sensor supply, an ideal feedback fraction `f=0.531` and a fixed reference of approximately `1.791 V` put the settled threshold near `0.84 V` when `a=0`, and near `3.495 V` when `a=1`. This follows from `V(IN+)=(1−f)Vref+f Vout`. An ideal static comparison has the desired falling assertion and rising withdrawal.

After the command crosses the low threshold, let the comparator's active output reach the endpoint and let the holder publish. Hold the resulting high-threshold feedback change back at IN+. When the command is subsequently released, its rising voltage can pass the still-low reference while remaining below the NAND's valid high region. The comparator can withdraw active early and the join can count a false return. In the other direction, a delayed return to the low reference can assert active at the next descending edge while the command is still above the valid low region. Both traces respect order on each individual path. Being near the comparator or sharing the output conductor does not alone bound the delay to the actual reference input relative to the actuation and observation paths.

The shortcut can satisfy the contract if it establishes the appropriate reference region at IN+ before allowing each opposite command leg. A separately qualified feedback settling bound could serve the same purpose. Those are additional causal or timing obligations for the comparator, beyond static threshold separation. Without them, do not substitute the wide-hysteresis output for the phase-closed active mark.

## Keep both thresholds inside their assigned regions

Use one low comparator and one high comparator at each observed node. Put only small hysteresis on each comparator so its whole threshold range remains in its own allowable region. The following nominal network is a source-based target for one node, such as U1. It uses the dual push-pull `TLV9032` in the 8-pin SOIC pinout, with a separate 5 V sensor domain and common ground. Pin 8 is the positive supply and pin 4 the return. IN1− is pin 2, IN1+ pin 3, OUT1 pin 1, IN2+ pin 5, IN2− pin 6 and OUT2 pin 7. The downstream receiver must accept the actual sensor domain's levels. Command drive into the 4.5 V NAND domain still needs a qualified separate interface. [TI SNOSDA3H, §§4.2 and 5.9](https://www.ti.com/lit/ds/symlink/tlv9022.pdf#page=4)

| Output | Nominal connections | Switching threshold referred to the NAND pin |
| --- | --- | --- |
| `low`, OUT1 | Actual pin at IN1−. IN1+ sums `0.823232… V` through 1 kΩ and OUT1 through 99 kΩ. | `0.815 V + 0.01 Vout`, which stays in `[0.815,0.865] V` for an ideal divider with feedback in `[0,5] V`. |
| `high`, OUT2 | IN2+ sums the actual pin through 1 kΩ and OUT2 through 100 kΩ. IN2− is at `3.485148… V`. | `3.520 V − 0.01 Vout`, which stays in `[3.470,3.520] V` under the same ideal conditions. |

For each comparator even intermediate feedback levels leave its threshold in the same allowable region. The low threshold stays above the guaranteed driven-low value and below the valid-low ceiling. The high threshold stays above the valid-high floor and below the guaranteed driven-high value. The nominal residual aggregate error budgets are strictly below `0.485 V` for low and `0.320 V` for high. These are the smaller distances to the corresponding drive and valid-input boundaries after using 25 mV on each side of the midpoint. Include reference and ratio errors, output overshoot, pin mismatch, supply and ground differences, input bias and leakage, offset, noise, and any dynamic deviation in the budget. High comparator input-referred errors are multiplied by 1.01 when referred to the NAND pin. Loading and slew have separate limits. Intermediate feedback can change timing or transition multiplicity even when it cannot move a bounded threshold into the invalid region.

The same actual sequencer must consume `low` and `high` as a qualified pair. Its stateful active mark stays at its previous state on `00` or `11` and changes only on the code for the opposite leg. A valid rising withdrawal thus needs a fresh high flag in addition to retirement of the low flag. The controller holds each command leg until its current qualifying evidence is observed. Static region separation reduces the wide feedback hazard. It does not prove one-shot flag transport, glitch-free behavior through the receiver aperture, or startup qualification.

## Scope of vendor evidence

TI Rev. H §5.9 gives the dual device's offset maximum of 2 mV at the stated reference common mode and 5 V operating point over −40 °C to +125 °C, and a minimum 60 dB common-mode rejection figure over the stated 5 V common-mode range. This is more targeted evidence than the earlier TLV7012 table, which gives a typical common-mode rejection figure and offset and hysteresis limits at half supply. If the 60 dB limit is applicable to the worst offset change from the reference point to each actual crossing, its input-referred ratio is at most 1 mV/V. Even allowing the full 5.4 V common-mode span would then add at most 5.4 mV, for a total of 7.4 mV before other errors and scaling. The table alone does not settle how that limit covers local crossover behavior or the assembled operating conditions. The numerical conversion is conditional on that interpretation. [TI SNOSDA3H, §5.9](https://www.ti.com/lit/ds/symlink/tlv9022.pdf#page=11) · [TI SLVSDM5F, §6.10](https://www.ti.com/lit/ds/symlink/tlv7012.pdf#page=8)

TI states that the TLV90xx family has no internal hysteresis and describes external positive feedback for nearby noise and slowly changing inputs. Its switching examples and typical delays do not establish a hard feedback or receiver timing bound. The reference values and resistors above define a nominal topology, not a loaded network qualification. A full device decision still needs actual reference and output load bounds, common-mode coverage, controlled startup, and the selected receiver's input and signal stability requirements. [TI SNOSDA3H, §§5.10, 6.4.5 and 7.1.2](https://www.ti.com/lit/ds/symlink/tlv9022.pdf#page=23)

## Smallest discharging evidence

The first comparison can isolate the command observer from the full pair. Distinguish the actual NAND pin, both comparator inputs, both flags at the stateful receiver, and the consumed active mark. For the wide-hysteresis negative control, hold just the feedback-dependent reference at its old qualified setting while delivering the opposite command leg. Any mark transition outside the required NAND voltage region refutes using that output alone. For the two-reference version, bound each actual effective threshold in its own window over the chosen supply, temperature and probe conditions, then require distinct qualified active and idle transitions in both command polarities. Separate chatter or incompatible load from a stale witness. Propagate one positive and one held-return trace to the actual `J_Y` before claiming endpoint correspondence.

**Assurance.** The counterprefix and divider equations are hand deductions. Primary-source evidence identifies the device, conditions and electrical limits cited. Physical chatter, output isolation, the characterized stateful cell, thresholds under assembled load, and the disturbance fixture remain open. The small-hysteresis dual comparator is a source-supported topology to qualify. No device test, simulation, remote proof or delegation ran.
