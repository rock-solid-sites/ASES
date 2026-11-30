---
title: A timed direct-control Y candidate and its startup discriminator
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
last_updated: 2026-11-30
---

# A timed direct-control Y candidate and its startup discriminator

An active-low timer can supply the `74HC74D` direct-command pulse without a shared clock. It moves pulse width into a local timed component. Two such timers directly wired to set and reset have a startup counterexample: both timer outputs are low during their power-on preparation, so both direct commands can be asserted simultaneously. A ready check at the holder after power-up cannot retroactively make this a valid initialization.

## Component candidate

Use two `LTC6993IS6-1` rising-edge, non-retriggerable monostables as set and clear pulse sources. For each TSOT-23 package, drive its `TRIG` pin 1 from the protected one-shot phase accept, connect `RSET=100 kΩ` from pin 3 to ground, and set pin 4 `DIV` to `V+` for code 15, `NDIV=1` and negative polarity. Use pin 6 `OUT`, pin 5 supply and pin 2 ground. A shared proposed 4.5 V supply is in the range of both devices. Use stable DIV, the documented decoupling and the specified load envelope. The calculator below applies at the datasheet test conditions and specified package temperature range with an effective `RSET` tolerance within 1% over that envelope. [Analog Devices LTC6993 Rev. F, Electrical Characteristics, Pin Functions and Table 1](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc6993-6993-1-6993-2-6993-3-6993-4.pdf)

The nominal active-low width is `1 μs × 100 kΩ / 50 kΩ = 2 μs`. The full-temperature `NDIV=1` rising-trigger timer width specification has ±6.0% device error from the formula. The effective resistor tolerance here contributes a separate factor. The conditional minimum at the timer output is `2 μs × 0.99 × 0.94 = 1.8612 μs`. This is a datasheet calculation, not a measured minimum at the storage pin. For each control path, if `d_down` is the delay of its falling edge and `d_up` the delay of its rising edge from timer to actual pin, pulse width there is `timer_width + d_up - d_down`. Consequently even here one needs `sup(d_down - d_up) ≤ 1.8412 μs` to imply the 20 ns required at the `74HC74D` pin under its applicable conditions. Threshold measurement and additional uncertainty use part of that slack. Logic-level compatibility, transition times, pin loading, and stable supplies are separate requirements. [Nexperia 74HC74 Rev. 9, Table 8 and Fig. 6](https://assets.nexperia.com/documents/data-sheet/74HC_HCT74.pdf)

Use one OR isolation stage per command, for instance two gates in a `74HC32D`. `S_n = timerSet_n ∨ inhibit` drives HC74 pin 4. `C_n = timerClear_n ∨ inhibit` drives HC74 pin 1. Keep `inhibit=1` at the actual command gates until the survivor has established timer readiness and ownership. For the first trusted data state keep the pair port closed, qualify both timer outputs high, remove inhibit, then deliberately initialize each bit with exactly one legal command and completion. Do not expose a spontaneous power-up Q. Any earlier behavior while component supply or input levels are undefined is outside the admitted logic interface. A board-level guarantee that no reset/source fault bypasses inhibit requires its own electrical design. The timer data sheet's startup time is typical. For configured negative outputs the transition to high after the supply and DIV settings settle is the available readiness signal; use this at the actual isolation controller. [Nexperia 74HC32 pinning and truth table](https://assets.nexperia.com/documents/data-sheet/74HC_HCT32.pdf) · [Analog Devices LTC6993 Rev. F, Fig. 6](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc6993-6993-1-6993-2-6993-3-6993-4.pdf)

In qualified operation the holder issues at most one trigger to the selected timer. Bind one accepted pulse at the actual command pin to the current phase. Observe its active level and subsequent release, and require the other actual pin to stay inactive. Check both protected read inputs have arrived and hold the intended stable pair after release, then issue one receipt. A follower command can require additional timer rearm evidence. The datasheet discussion of the rearming interval and typical trigger recognition specifications does not establish a worst-case controller rearm guarantee for a particular routed trigger. Capture, grants and receipt use never depend on an inferred reset from elapsed time alone. An unchanged bit can bypass physical commands under the [changed-footprint proof](Transition-acknowledged-changed-cells.md). If an experimental comparator deliberately pulses for an unchanged bit, output equality cannot witness pulse acceptance.

## Cheapest collision before an experiment

For both negative-polarity timer devices the data sheet specifies that OUT is held low through startup, before the switch to idle high. Thus a direct wire from each OUT to the respective active-low HC74 input admits `1SD=0,1RD=0` whenever logic inputs are valid and the two startup intervals overlap. The HC74 truth table gives noncomplementary outputs for that input combination. Releasing the two inputs with unqualified skew cannot establish the desired initial value. Even treating ambiguous initial outputs as unavailable does not justify the assumed old pair for the first `pair` decision. The isolation and explicit initialization above remove this activation within the declared logic envelope. They do not constitute certification of startup or power-loss behavior below that envelope.

This alternative eliminates the external sustained-feedback observation for command withdrawal only by trusting the HC74 and the qualified pulse. It uses the timer's internal gated oscillator. It qualifies for a comparison that removes a shared periodic clock and shared effect edge, while an oscillator-free comparison needs the causal feedback path or another untimed mechanism. Timer expiry only controls pulse duration. The receiver-settlement and receipt-retirement obligations still come from the pair holder's actual Y and observation paths.

## Preparation for discrimination

- Probe both timer outputs, both command pins and the isolation enable at the affected gates. Compare direct unmasked startup with a guarded, explicitly initialized sequence in the model first. The deciding observation is whether an active simultaneous set/clear or uninitialized pair can reach a protected current claim. An invalid raw value during opaque initialization is evidence about component behavior, not by itself a published error.
- With intended power, load and margins, pair a changed-bit set and reverse clear with an unchanged-value control. Require one bound command, pulse width meeting the storage profile, actual inactive opposite control and a correct accepted pair. Before any electrical fault injection select an arrangement that can change causal timing without silently changing thresholds or stress conditions.
- Hold the actual Y return path and try a subsequent opposite request. It must not cause an overlapping pin command or stale result. A separate tight rearm control tests whether the supposedly eligible trigger is observed as a pulse. Wait for actual acceptance in the control path. Treat missing pulses as a readiness/configuration result and report any resulting non-availability.

**Assurance and status.** The component selection, startup deduction and conditional width arithmetic follow the linked parts' stated behavior. No timed component, protection circuit, board or model was run. The proposed isolation circuit needs startup/power sequencing qualification, and the actual timer, monitor and actuator envelope must be frozen and admitted before executing this discriminator.
