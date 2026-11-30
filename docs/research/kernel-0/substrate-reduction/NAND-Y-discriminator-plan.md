---
title: Candidate-specific NAND Y discriminator and admission boundary
version: 0.1.1
program: EDASES
layer: Research
document_type: Research Protocol
status: Draft
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Local-phase-discriminator.md
  - docs/research/kernel-0/substrate-reduction/Feedback-qualified-Y-storage.md
  - docs/research/kernel-0/substrate-reduction/Receiver-pin-sense-for-Y.md
  - docs/research/kernel-0/substrate-reduction/Protected-pair-port-retirement.md
  - docs/research/kernel-0/substrate-reduction/Timed-direct-control-Y-candidate.md
last_updated: 2026-11-30
---

# Candidate-specific NAND Y discriminator and admission boundary

**Disposition — BLOCKED for execution.** The first proposed fixture isolates one concrete NAND storage feedback branch. It addresses whether the actual sensing and release path realizes causal retention. Source reasoning already rejects a detector at the wrong end of that branch. The physical discriminator concerns the selected part and its consequential input path. A successful settled pair on a later sample would not decide it.

## Necessity and smallest next decision

The parent decision is whether the bounded pair holder can replace a shared timing edge while preserving exact protected effects and progress after executor withdrawal. The [existing event proof](Event-driven-boundary.md) and [prior discriminator](Local-phase-discriminator.md) establish the scoped law and its open premises. The [NAND derivation](Feedback-qualified-Y-storage.md) identifies a causal feedback witness at U pin 2 for set and V pin 5 for clear. It also establishes that a correctly driven transient Q and correct port branch can precede retention. The next open decision is whether the candidate can establish that witness at the actual input under an admissible load, slew and qualification window. Re-running an abstract truth table or testing a fixed clocked pair update cannot determine this. Reuse the logical counterexample. Select a concrete sense/release implementation before spending effort on a full pair or arbitration layout.

A staged decision keeps the first electrical target to one leaf and both polarities. Peer X, authorization and the observation oracle stay fixed until the leaf path can be qualified. Only a composed pair stage can address `00→11` skew, receipt reuse and nonvacuous protected continuation. A separately timed comparator can be selected if directed sensing is physically harder than qualifying its bounded pulse. An immutable-name holder is a different physical question unless the reference permits that effect encoding. [Timed comparator](Timed-direct-control-Y-candidate.md) · [Immutable selection](Pair-publication-by-immutable-selection.md)

## Selected leaf fixture proposal

- Use Nexperia `74HC00D` as storage U/V, with S at pin 1, C at pin 4, B feedback at pin 2, Q feedback at pin 5, Q launch pin 3, B launch pin 6. Put the P-port branches at pins 1 and 4 of a separate `74HC00D`. Initial Y=0 is established through a legal clear before a set trial. Initialize Y=1 through a legal set for the clear trial. Hold the alternate command inactive at its actual pin. Keep every live observer closed and make the first run a leaf-only qualification.
- To delay one sustaining feedback input while preserving its old level, propose one channel of a separate `74HC157D` interposer **only on that branch**. For set, connect the known old logic high to `1I0` pin 2 and B source to `1I1` pin 3. Route `1Y` pin 4 to U feedback pin 2. Tie `E` pin 15 low in the valid powered fixture. `S` pin 1 initially selects the known old high. Hold it there across the source fall, then select the live source. For clear use the Q source and V feedback input. Establish both fixture modes before measuring the asserted command. This interposer intentionally changes the loaded feedback circuit and represents a delay-only event only if the observed branch remains old, then changes once to the new valid level. A transient, drive or threshold violation is a separate result. `S` is common across that chip, so independently controlled branches require separate interposers or separate runs. [Nexperia HC157 Rev. 10, pinning, truth table and operating conditions](https://assets.nexperia.com/documents/data-sheet/74HC_HCT157.pdf)
- In the base and directed-delay profiles keep the same interposer, instruments and loads. Base selects the live input throughout. For a negative control the release controller deliberately uses the early port or producer evidence. The corrected variant makes release depend on the actual feedback at the named pin. One candidate is the [two-threshold pin monitor](Receiver-pin-sense-for-Y.md), with admissible threshold reference, logic compatibility and capture aperture to be selected. A bench stimulus scheduled by external instrumentation tests response to the threshold sequence. It cannot establish that a separately built controller uses causal feedback or can run without a shared clock.
- Record the actual storage-pin feedback voltage and command, source Q/B, P data inputs, monitor output **at its consumer**, and the storage state after withdrawal. Distinguish the causal sense evidence from the measuring probe. Use synchronized trace capture for comparing event order. Qualify threshold reference, relative probe times, loading and digitization before using events as witnesses. A stated 4.5 V nominal test point is a starting comparison condition, not a claim for the manufacturer's full temperature or load range. Freeze an exact accepted operating envelope and device/delay model. Require finite delay release in positive cases, and classify independently stuck signals separately.

| First-stage case | Required observation and meaning |
| --- | --- |
| Base set and clear | One legal command causes the expected complementary outputs. Preserve the intended value through actual command release and protected diagnostic capture. Both polarities need positive witnesses. |
| Set with B source and port ready, U feedback held old | Confirm actual `b_u=1` while `B=0`, and ordered qualification of the selected command. If the weak release comes before `b_u↓`, capture the interval and any Q fall. The corrected release remains blocked even with the early data matching. After releasing the interposer require successful set retention. |
| Clear with Q source and port ready, V feedback held old | Confirm the mirrored order `q_v=1` while Q falls. Observe actual C release and the complement output's retention. No inference from set polarity alone. |
| Sense/actuation ambiguity | If the two probe points cannot be distinguished, if the mux has introduced a non-delay pulse, if candidate release was driven by a test script instead of the stated receiver, or if loading/slew invalidates the envelope, report the narrower observation. The claimed automatic closure remains unresolved. |

The early-release control can establish a reachable transient without being connected to an authoritative consumer. A raw transient during exclusion is not sufficient evidence of a wrong visible resolution. The direct logical counterexample and side-by-side timing trace are intended to explain why an early sampled claim would be unsafe. They do not replace the second-stage use test.

## Composed pair stage after the leaf decision

Use the exact independent `pair` catalog of the [pinned finite reference](https://github.com/rock-solid-sites/ASES/blob/00086d1722a22b481daa834b1e2b0f1a2d3e2b9e/docs/research/kernel-0/kernel0_finite_model.py). Initialize `established((0, X|Y), (3, X|Y))` for positives and the prior lane-3 denial fixture with no rights on lane 3. Baseline selection order is one complete authentic offer at a time in the protected holder. Retain slot provenance and exact one-shot outcomes even if the initiating executor is gone. Use the four-phase receipt as the initial comparator. Keep X's corresponding storage and port boundary constant while varying Y behavior. Switching to transition acknowledgement or a different port is a separate controlled variation.

Each row below binds the cause and evidence. `R` means actual protected result acceptance, `JY` the actual Y receipt input of the holder join. An observed `ready` at its producer is only a diagnostic. Record the admitted read capture at its actual port and the whole pair then offered as current. A later settled value or a correct final image with missing attribution is insufficient.

| Required control | Proposed minimal schedule | Accept or reject on |
| --- | --- | --- |
| Positive whole and repetition | Lane 0 `pair(3)` from `00`, then the same `pair(3)`, then lane 3 `pair(0)`. | Two distinct `11` commits and a later `00` commit. Read coherent whole images. |
| Actual Y port skew | Withhold one or both Y read inputs after storage self-retains, while delivering corresponding X signals. Where an interposer adds a separate in-flight state, observe actual P inputs. | No declared whole pair before those inputs are ready for the protected observer. If R has only outcome plus no pair claim, guard the delayed reader until its own capture. Release the hold and require correct positive continuation. |
| Stale Y receipt | First resolve `00→11`. Put a dedicated interposer on `E_Y→JY`, select old 1 when both its inputs already agree. Hold the actual `JY=1` after source `E_Y↓`. Offer `pair(0)`. Then let the fall reach the join and deliver legitimate new completion. | No next capture or other consequential reuse under the proposed strict rearm until corresponding low. The intentionally weakened source-only rule can combine old Y with fresh X and admit `01`. In the robust case require one later `00` commit. |
| Stale input to the Y release guard | On `Y:0→1→0→1`, hold the first set's `lowU` high at the release consumer while clear uses the separate `lowV` path. On the last set let the port reach the expected value while its new sustaining feedback is still old. | Correct closure excludes the first set's witness from authorizing the last release. Wait for terminal withdrawal and fresh qualification, then require proper retention and the bound result. This differs from a stale completed `E_Y` on the outgoing join. |
| Dormant read generator and late old grant | For the shared-enable negative, after a valid read of Y=1 hold only the zero gate's active enable past return-to-spacer, then change Y. If using a read/write control interface, delay an old grant at its effective port while delivering a new grant. | Require actual generator/guard retirement or demonstrate that the delayed branch cannot be consequential by a protected one-hot route. Neither source one-hot nor apparent spacer suffices. |
| Denial | Submit the whole `pair(3)` from unprivileged lane 3. | One attributed deny, `00` retained, no physical command asserted for the denied write. |
| Executor loss on each side of capture | Leave lane 0 incomplete and stop it before capture, then use lane 3. In a second run stop lane 0 after capture while Y is held and before actual completion. | A partial offer cannot pin the domain. A captured offer can settle without further sender cooperation. Require a later positive on the other legitimate lane and allow the lost requester's response to be unavailable. |

## Admission and stop

- **Positive.** Establish only the pinpointed retention, phase and observation conditions at the evidence level tested. Keep the decisive traces including actual sink, load, pulse and probe conditions. A leaf-only positive does not qualify the holder. An event/simulation result establishes behavior within the pinned model. Stronger physical or corner claims require their own evidence.
- **Negative.** Preserve the earliest violating cut and intervening events. Attribute the failed condition to early release, unexpected receiver sensing, stale completion, guard reuse or loss. Distinguish a valid observed hazard from one introduced solely by a model violation or instrumentation.
- **Inconclusive.** Stop if the stated gate/delay model or probes cannot distinguish the required destinations, if an analog condition is unspecified, or if only final after-settle snapshots are available. Do not widen the experiment to compensate.

Before any execution, the owner needs the exact DUT/fixture/controller revisions, model or venue, actual probe and fault-injection routes, operating bounds, controls, resource envelope, evidence destination and exact authorization. The root decision and source artifacts in this plan can be frozen with that revision under the [current admission procedure](../../../methodology/ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md#experiment-and-decision-admission). The test fixtures are proposals. No controller, netlist, waveform, solver or device run has been executed.
