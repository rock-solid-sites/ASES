---
title: Consequential read and write handoff for the pair holder
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Report
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Protected-pair-port-retirement.md
  - docs/research/kernel-0/substrate-reduction/Feedback-qualified-Y-storage.md
  - docs/research/kernel-0/substrate-reduction/Combined-event-level-realization.md
last_updated: 2026-11-30
---

# Consequential read and write handoff for the pair holder

One-hot grants at an arbiter's outputs are weaker than exclusion at the ports they control. A delay in withdrawing an old grant can overlap an otherwise correct new grant at a different sink. The old owner must close its consequential paths before the arbiter can transfer the resource, or the old activity must be structurally harmless. This applies even if an electrical mutual exclusion element (MUTEX) successfully filters metastability.

## A two-way control candidate

Take the published Sparsø–Furber CMOS MUTEX topology with its separated cross-coupled request circuit and threshold detector. Use its `R1,G1` pair for read reservation and `R2,G2` for write reservation. In that topology grants assert high only after the threshold detector sees an internal differential. The cited analysis optimizes uncontested delay. It supplies a circuit candidate and description of filtering, and leaves head-to-port conformance to this application. A plain cross-coupled logic latch with a Boolean truth table does not substitute for that detector. [Mettala Gilla et al., Fig. 1(b), §II](https://arc.cecs.pdx.edu/wp-content/uploads/2023/04/MettalaGilla_MEsizing_TCAS2019.pdf) · [Zhang et al., §§I–III on test coverage](https://www.inf.pucrs.br/~calazans/publications/2015-ASYNC-Mutex.pdf)

Use a protected local request latch on each input. A locally complete, authentic offer can request a reservation; incomplete offers have no request to this arbiter. Only the protected owner may clear the request, after the corresponding grant is consumed and its protected phase is retired. Executor withdrawal before eligibility leaves the arbiter idle for that lane. After capture, the holder retains the needed evidence, including disposition and any port progress. The executor cannot release a grant into the next phase or keep a protected current-use gate open. The reservation switch does not resolve the authority law. Write resolution still uses the qualified current view when the grant is consumed.

| Reservation | Consequential enabling path | Prerequisite to releasing the reservation |
| --- | --- | --- |
| Read | `G1 → read phase latch → actual port enable pins` or a protected snapshot acquisition. | Finish old authority-dependent uses. For the live port, close the actual generators and retire their receiver traffic. For a snapshot, finish the actual aperture and retain an immutable result before releasing the common resource. |
| Write | `G2 → one-shot offer capture → endpoint write control pins` and the attributed result gate. | Actual write and publication complete. Retire the controls and consequential receipts, including the read-facing currentness gate. A stale write grant cannot enable a second capture. |

The filtered grant is consumed by one phase-owned latch before entering a protected use. A persistent grant level has no direct bypass to the write pins or the port. A release is sent to the corresponding actual MUTEX request input only after those use conditions hold. Old routed grant transitions can be ignored by the consumed phase latch until old grant traffic itself closes before local rearm. If a grant signal is instead used directly as an enable, it must be inactive at its *consequential sink* before conflicting access becomes possible. The unconsumed new owner may wait for other phases to retire.

## Handoff lemma

Let `use_A` be any old observation or effect which needs the shared current image, and let `use_B` be a proposed conflicting access under a new reservation. Suppose `retire_A` is held until all such old uses have finished and no old activation can start another one. A use of a stable immutable record under its own snapshot contract is outside this conflict relation. If the release of A's reservation at the arbiter is causally downstream of `retire_A`, and B cannot begin its protected access until after the arbiter transfers ownership, every `use_A` ends before B can affect the common image. This gives the serial order needed for the pair. The argument is symmetric across subsequent transfers. No bounded grant time appears in the lemma.

The lemma uses a one-shot grant acceptance per protected request. If requests, arbiter outputs, and consumer enables are separated by independent positive delays, replacing `retire_A` with a falling grant at its source is unsound. Let the arbiter drop `G1` then raise `G2`. Deliver `G2` at the write endpoint while `G1` is still visibly high at the live port. Let the X destination change while Y is still old, and let an admitted port read acquire both under the still-live grant. This exposes `10` during `00→11` even if the arbiter outputs were never both high. A protected latch that has already suppressed all old uses makes this trace unavailable. A combinational priority `readGrant = readReq`, `writeGrant = writeReq ∧ ¬readReq` has a related prefix. A new read can enable before cancellation of a previously active write reaches its controller. A Boolean mutually exclusive steady state supplies no handoff order.

## Scope of arbitration and progress

The window of contention for the pair is the local protected reservation, which depends on complete locally observable offers. There is no requirement to decide the order of physically remote proposals whose data have not arrived. In the declared event model the filter may withhold both grants while contention is unresolved. Acceptance requires a positive finite schedule for each uncontested complete offer, including an alternative lane when a source stopped before capture. It requires a positive continuation after post-capture loss because the survivor owns release. It does not impose an upper bound on metastability or authorize an early effect when the filter is silent. Conditional analog safety still needs an actual filtered-grant implementation, receiver thresholds and a recovery envelope. [Marino, *General theory of metastable operation*](https://doi.org/10.1109/TC.1981.6312173)

The local MUTEX can leave this proof slice if read and write entry are already serialized by a protected producer with a causal handoff, or their independent paths use disjoint resources. This transfers or removes the selection conflict. It does not implement independent contenders by inspection of instantaneous levels. An immutable copy makes later snapshot delivery disjoint from subsequent writes, but the capture aperture remains a shared-current-image event. A reader entitled to perform a later effect using current authority needs a renewed proof at its actual effect boundary. A finite snapshot port can isolate a stalled response only until its held storage is needed again. Explicit deferral, authorized slot retirement, or more protected immutable capacity are separate choices.

## Candidate-specific preparation

With one complete requester on each side, record `R1/R2` at the MUTEX, `G1/G2` at the detector and phase latches, actual read-enable pins, capture/closure at any snapshot, write and receipt pins, and accepted outcomes. First demonstrate correct uncontested reads and writes. Then hold an old read access open while presenting a legal write. The new write may be pending but cannot modify the live view until the actual read hazard is closed. In the deliberately weakened handoff, delay only the old grant path while moving the novel grant quickly. Raw one-hot success at the detector is not acceptance. Include the mirrored write-to-read case and a post-capture lost source. A separate analog filter test would vary near-coincident arrivals and observe whether an uncertain internal state can reach both grants, or reach either port as an unauthorized pulse; finite testing cannot establish a deterministic resolution bound.

**Assurance and status.** The handoff lemma and countertraces are logical results conditional on the reservation and wire contracts. The published MUTEX is a candidate topology. This work supplies no chosen process, receiver cell, full layout or electrical characterization. The least expensive next discriminator is gate-level handoff with independently delayed sink grants under the stated digital grant contract. Simulating or testing the analog detector is a separate evidence level and needs exact admission.
