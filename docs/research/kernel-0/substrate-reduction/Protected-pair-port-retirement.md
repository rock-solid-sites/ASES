---
title: Retirement and snapshot capture at the protected pair port
version: 0.2.0
program: EDASES
layer: Research
document_type: Research Report
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Feedback-qualified-Y-storage.md
  - docs/research/kernel-0/substrate-reduction/Event-driven-boundary.md
  - docs/research/kernel-0/substrate-reduction/Publication-without-pausing-readers.md
last_updated: 2026-11-30
---

# Retirement and snapshot capture at the protected pair port

A spacer at the receiving port confirms that the visible rails are idle. It can conceal an enable that is still high at a generator for a rail that was inactive in this read. A later write can activate that generator. Closing the actual enable sinks before changing their data prevents this failure. A protected read snapshot offers a different boundary. Once a coherent copy is closed and retained, the writer can continue while that copy is delivered as a snapshot of its capture cut.

## Live NAND output port

In the [pin-level candidate](Feedback-qualified-Y-storage.md), Y uses the two gates of package P. The active-low output `z_b` is `NAND(g_b,d_b)`, where `g_b` is the read enable at the corresponding actual gate pin and `d_b` is the settled rail for value `b`. The legal enabled word has exactly one low rail. The spacer is two highs. There are distinct ports for X and Y. The holder grants one protected read transaction with a coherent stable pair. The receiver consumes one complete value under the read grant and echoes capture. This can be a surviving protected copy interface. A requester that can disappear must not own the release of the holder's port.

With one admitted read, the old value remains fixed during output generation and close. On close, keep it fixed until both `g_b=0` at the actual P gates for every bit that may change. A rail that was never active has then remained high. The active rail receives its withdrawal at the actual receiver after its assertion has been observed there, before that receiver is rearmed. Because each branch is ordered and neither its data nor its enable can reassert during this interval, the receiver's captured spacer is terminal for that transaction. Keep capture attribution, the response lifecycle and guard closure distinct. In particular, a previously initiated authority-dependent use needs a complete result or retirement before a conflicting write. This protocol assumes one effective holder admission, including any local read/write ordering. It supplies no bounded-time arbiter or external isolation.

### Why a spacer alone is insufficient

Start with Y=1 and both local enables high for read A. Then `d_1=1,d_0=0` and `z_1=0,z_0=1`. Close A by lowering the source enable. Deliver it to `g_1` but hold `g_0=1`. The active rail returns high at the receiver. `z_0` has never been low, so the receiver sees a complete spacer with no evidence about the delayed enable on the other gate. The writer next changes Y to 0. If `d_0` rises before `g_0` falls, `z_0` asserts a late zero rail outside the admitted read. This is a false new data transition on one bit and is possible with FIFO wire behavior. No malformed rail at the source or spurious input transition is needed.

A receiver that consumes only while assigned a fresh read can hide the raw pulse. Its next acceptance still needs retirement evidence. Delay the late `z_0` pulse in the receiver branch. Let `g_0` fall, restore Y to 1 with a second write and grant read B. Deliver the old low first while delaying B's true `z_1` low. A receiver armed by the grant and accepting the first one-hot word can then consume Y=0 even though Y=1 throughout B. The correct X rail can arrive in time. Waiting for the apparent spacer before granting B does not exclude the late pulse, because the receiver saw that spacer before the pulse was generated. This counterexample distinguishes retirement of a data observation from retirement of a *generator*. A receiver with independently established suppression or phase binding does not use this weak rule.

For each generator whose data can become active before reuse, either prove its consequential enable is low before that data change, keep its old read data frozen, or prove that any surviving transition cannot be accepted in an old or future read. A rail whose data will remain zero throughout the vulnerable interval cannot produce this counterexample. If both Y values can be written and both generators can remain independently enabled, protecting only the previously active rail leaves a missing premise. Reporting both logical output levels at one detector is weaker than satisfying the causal conditions at the read consumer. [Selective reset](Selective-reset-evidence.md)

### Eliminate dormant-enable closure by routing one enable

Modify the candidate at the source of the two P enable pins. Instead of fanning one enable out to both gates, keep separate locally protected `g_0,g_1` channels and activate only the rail for the captured current bit `b`. For Y, P pin 2 enables the true rail and pin 5 the complement. The controller selects one of them using the qualified old image, while exclusion holds `d_b=1,d_(1-b)=0` at the actual data inputs. The unselected channel must emit no transition. Independent wiring and a phase-owned one-hot decoder matter here. A delayed complementary decode of a mutable selection can reintroduce an unintended enable.

Induct from both enable pins idle and no pending transitions. The selected falling output must be consumed before the controller releases this grant. Keep data fixed until its rising withdrawal is observed at the actual read receiver. Since `d_b=1` throughout, the observed withdrawal of that same output proves the corresponding enable went low at its actual generator. The ordered channel and terminal decoder guarantee no later assertion remains. The unselected enable has remained low throughout. Thus both inputs are known retired without an independent sense of the dormant pin in this variant. This changes the wiring obligation from acknowledging a fork to proving a protected route was never armed. The original common-enable design cannot use the same inference. The active-rail handshake still certifies receipt retirement, and stable data and one-shot attribution remain prerequisites.

A weaker reduction can let an unselected rail stay masked while a bit is provably unchanged. Before a later reversal, it needs sink evidence that *all* outstanding enable events on that generator have retired. A low sample taken while an earlier high has not yet arrived is consistent with a subsequent late pulse. Skipping acknowledgement on several idle read phases cannot be recovered from a single low observation without a sequence bound, ordered barrier, or a structural no-send guarantee. This distinction matters if the controller uses the changed-cell footprint to choose which ports to drain.

The cheapest discriminator between the two wirings keeps the old read value stable, delays the unselected enable route, and then attempts the opposite write. The shared fork can admit an old in-flight high even though the output was always spacer on that route. In the separately routed candidate there is no legitimate earlier high on that route to delay. Probe the decoder and actual generator pin to verify the absence claim, and then require a positive read under the opposite selection. Merely slowing a permanently disabled path tests neither route correctness nor nonvacuity.

## Copy and isolate the read instead

An alternate port has a one-read snapshot slot. For a concrete receiver component, put X and Y at `D0` pin 2 and `D1` pin 3 of Nexperia `74HC573D`. Pin 11 `LE` controls capture. Pins 19 and 18 hold the copied values after closing, subject to the component conditions. Pin 1 is active-low output enable. In the transaction envelope, the latch output can drive a separate protected local receiver, with reporting permission supplied by the receiver's valid handshake. A high-impedance output from `OE` alone supplies no evidence of a valid observation. [74HC573 Rev. 9, tables 2, 3, 7–9 and Figs. 6–9](https://assets.nexperia.com/documents/data-sheet/74HC_HCT573.pdf)

After reading the current protected cut, hold the writer until the intended pair is stable at both actual D pins, the `LE` high minimum and D-to-LE setup and hold are met, and LE has closed at the latch. At 4.5 V across −40 °C to +85 °C the stated minima for `74HC573` are 20 ns LE high, 13 ns setup and 5 ns hold under the datasheet conditions. These values constrain a local acquisition, not a periodic clock. Include actual voltage and load for a qualification. Use a causal copy-complete or a characterized timing path to the actual receiver latch. Merely transmitting `LE↓` at the controller is an earlier event. Make the copied rails usable at their actual downstream inputs only through the slot's outcome protocol.

Once that cut is closed, the holder can release the shared read/write interlock. The port slot remains sealed until its own permitted consumer lifetime ends, then is rearmed under a fresh read identity and terminal old-path conditions. The reader observes the snapshot from the capture cut, which occurred during its operation. That snapshot may be historical at delivery. A contract requiring the live value at the later response cut needs validation there or a longer hold. A protected use of authority also needs an appropriate current-use gate, even if it possesses coherent old data. With a finite slot budget, stalled consumers can defer later reads unless the protocol explicitly cancels and retires their slots or uses immutable names. Extra capacity does not license overwriting an in-use slot. [Prior immutable-selection and validation result](Publication-without-pausing-readers.md)

**Short proof.** Let `c` be the protected copy closure. The writer hold and local latch aperture condition give both latch values from the same published image at `c`. Between `c` and authorised slot retirement, post-close writer transitions cannot change either captured bit. All admitted observations of this slot therefore project to `c`. If the controller allows a write before the actual close/hold finishes, independently early X and late Y at D can yield `(1,0)` when the only published pair cuts were `(0,0)` and `(1,1)`. If the slot is overwritten before the downstream copy ends, the same split can occur outside the holder. These failure modes concern distinct lifetimes.

## Publication versus later read readiness

When the reference permits temporary read unavailability, publication needs the actual authoritative current pair and attributed result at the **publishing** boundary. It can precede readiness at another read consumer that has no entitled old use and stays closed until it can obtain the correct selected image. For example the holder may publish at `R`, then copy the pair only on the next protected read. The read's acceptance becomes a second cut with its own sink completion and currentness rule. A stale open or an old ``ready`` signal at that consumer violates the premise. If `R` itself presents a pair as the confirmed effect, its actual data inputs belong in the publication completion set. A passive mirror and a protected outcome consumer impose different constraints.

## Discriminating cases

| Case | Required evidence and decision |
| --- | --- |
| Late inactive enable on the live port | Show at P that the active rail has retired and the inactive enable is still high. Delay only that enable across a Y reversal. A raw false pulse refutes the proposed spacer-only closure; a fresh read that accepts the pulse refutes that receiver's phase binding. Probe the actual receiver inputs as well as P pins. |
| Protected stop-and-go on the live port | With the previous value held until both enables are off, require complete spacer at the receiver and positive later reads of each legal Y value. Keep read A's consumer paused at the relevant boundary. If capture has not occurred, allow deferral. If captured and released, the holder must have a positive continuation without the caller. |
| Early LE release or early source reuse | Hold `D1` independently behind `D0`, or let a new write enter within the hold aperture at the latch. An out-of-aperture trace is a qualification failure even if its sampled word happens to be correct. The admitted comparator keeps the pair stable across the actual interval and exports precisely the captured result. |
| Snapshot lifetime | Keep read A's copied response pending after LE closure. Commit a later opposite pair and successfully report the copied old pair as A's snapshot. Attempt a second capture into the occupied slot. It must defer, use a different reserved slot or have a justified retirement. Any current-use consumer requires its own revalidation. |

**Assurance and status.** The live-port counterexamples and snapshot argument are deductions in the stated event and latch models. The datasheet identifies pins and timing limits for one copy component. The read/control arbiter, consumer and pin-sensing implementation, loading and fault envelope remain qualification work. The cases are preparation only and await admission.
