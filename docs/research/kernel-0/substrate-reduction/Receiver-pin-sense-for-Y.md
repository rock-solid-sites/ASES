---
title: Receiver-pin sensing for the NAND Y endpoint
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Report
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Feedback-qualified-Y-storage.md
  - docs/research/kernel-0/substrate-reduction/Pair-holder-relative-timing.md
  - docs/research/kernel-0/substrate-reduction/Pair-holder-completion-dependencies.md
last_updated: 2026-11-30
---

# Receiver-pin sensing for the NAND Y endpoint

The explicit feedback candidate needs evidence at a particular receiving pin while the protected command is held. A two-threshold sensor at the pin can distinguish a guaranteed logic level from an indeterminate one. That replaces a bound on the source-to-receiver settling time with a bound on voltage correspondence and a stability window. It still does not certify internal gate transitions or the age of the completion receipt.

## Bind sense to the actual pin

For set, take the sense node at `b_u`, storage U pin 2, after the feedback branch. For clear use `q_v`, storage V pin 5. Observe port data independently at P pins 1 and 4. A second sense branch from the output launch pad or before a delay element cannot certify either receiving pin. A proposed device is one dual push-pull comparator `TLV7012` per sensed node for separate low and high threshold flags. Low detection compares a low reference on the positive input to the node on the negative input. High detection compares the node on the positive input to a high reference. Neither flag means unavailable. The join consumes a qualified phase result from those detectors rather than the raw asynchronous flags. The parts specify hysteresis and power-on behavior. Offset limits are stated under particular common-mode and supply conditions and transition times are given under test conditions. The device is a candidate, without a completed loading or corner analysis for this circuit. [TI SLVSDM5F, §§6.10–6.11 and 7.4](https://www.ti.com/lit/ds/symlink/tlv7012.pdf)

At 4.5 V, for the `74HC00D` over −40 °C to +85 °C, guaranteed logic input regions extend up to `L = 1.35 V` for low and down to `H = 3.15 V` for high. Under the stated 4 mA output conditions, an HC00 source promises low up to `O_L = 0.33 V` and high down to `O_H = 3.84 V`. The resulting voltages below are feasibility margins between output and input specifications. The *actual* driver must meet the appropriate bound including loading from feedback, read pin, sensor and probe. The data sheet also bounds the permitted input transition rate. Introducing slow test edges outside that range is a change of model. [Nexperia 74HC00 Rev. 11, Tables 5–6](https://assets.nexperia.com/documents/data-sheet/74HC_HCT00.pdf)

Let `ε` bound the sum of reference error, comparator threshold displacement (including used hysteresis edges), pin-to-sense voltage difference, supply/reference offset and allowed noise over the qualifying window. Let `l,h` be the proposed low and high nominal thresholds referred to the pin. Sufficient strict inequalities for safety and normal detection are

```text
O_L < l − ε_L   and   l + ε_L < L
H   < h − ε_H   and   h + ε_H < O_H.
```

The first pair ensures a guaranteed actual low will be detectable, while an asserted fresh low never certifies a voltage outside the guaranteed low region. The second pair gives the analogous result for high. The best symmetric voltage budgets in these intervals are obtained by midpoint thresholds `l=0.84 V` and `h=3.495 V`, with budgets strictly below `0.51 V` and `0.345 V` respectively. This follows by maximizing the smaller distance to the two ends of each interval. The bounds do not imply the proposed device or a divider meets them. In particular a comparator offset specification taken at half-supply cannot be blindly transferred to two different threshold common modes. Pin thresholds and logic output compatibility with the receiving phase latch also need to be established as joint operating conditions. Typical propagation numbers give no hard response time for this interface.

## Close the observation in time

A comparator flag can be delayed even when it truly measured the intended region. At acceptance, require that the certified pin has remained in the same region since the relevant crossing. For the NAND candidate that stability is backed by the held one-hot write, a source state with no prior contrary transitions pending and a monotone new arrival until withdrawal. Then variable comparator delay is safe, because delayed recognition cannot precede the event it certifies or invalidate it. Compare the actual sensing window against the input stability needed for `S_n` or `C_n` release. Pin DC truth tables do not on their own prove hazard-free analog behavior at closely timed inputs.

The holder must route each flag as a phase-qualified result. Known opposite value at the prior endpoint, one transition per marker and acknowledged prior state can ensure freshness for a changed value. A repeated same-value command must still have fresh local request acceptance; reusing settled data evidence alone cannot create another outcome. On a reversal, independently delayed comparator outputs can momentarily make both old and new flags high at the join. A controller treating such a pair as a current one-hot indication needs a real retirement check for the obsolete flag. Even a single expected flag test is insufficient if that flag could survive from an earlier same-polarity use. The quiet port counterexample is an instance of the same distinction between an inactive-looking signal and a retired producer.

**What this moves.** Output speed and data transport can stay untimed at this interface, provided the measured receiver condition persists and the mark is accepted once in the right phase. The sensor substitutes its level, loading and stability contract. It does not establish old write closure, the opposite command pin's idleness, `JY` retirement, the guard at the read consumer or isolation from bypass paths. This supplies a candidate path for the missing pin witness and preserves the need to characterize the physical cell.

## Preparation and evidence decision

1. With a single held set, bring the feedback source and port branch to the new value while delaying only `b_u`. Record the `b_u` voltage, threshold outputs at their actual receiver, `S_n` at U and Q retention after release. A correct phase controller waits for the pin-qualified low even if an upstream detector reads low already. Mirror this for clear. Characterize sensing both in isolation and at the declared probe load.
2. Hold the source in the band between `l` and `h` with the protected port closed. The monitor must allow unavailability. That is a separate diagnostic from a bound on legal transition slew or normal gate behavior. Do not accept a measurement if the probe, delay fixture or threshold settings move the component outside the conditions being claimed.
3. Include a later reversal in the proposed test plan with asynchronous high/low flag transport and hold the consequential accept path. A raw flag from the previous phase cannot qualify command withdrawal or rearm for the next. The positive control is normal bounded-voltage delivery with actual release and correct whole read. Failure at this stage narrows the next candidate to relative timing, local sensing with physical closure, or the separately characterized macro.

**Assurance and status.** The voltage windows and phase implication are deductive calculations from a conditional sensing model and the cited component tables. No threshold calibration, comparison circuit, board model or hardware execution has been performed. Exact monitor/logic compatibility, an admissible slew-and-delay fixture and the receiver stability envelope remain prerequisites of any measurement.
