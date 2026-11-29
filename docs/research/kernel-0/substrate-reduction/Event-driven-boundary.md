---
title: Which timing obligations can a local event boundary carry?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Timing-obligations.md
  - docs/research/kernel-0/Kernel-0-Evidence-Packet.md
last_updated: 2026-11-29
---

# Which timing obligations can a local event boundary carry?

A protected local holder can refine the bounded sequential transition law using only causal events. It can expose whole effects while data fields change separately, even in the absence of a full-image atomic write. It needs a sound local completion signal and control of the paths that can use the changing fields. This is a constructive event-level result. Actual circuit refinement remains open.

## The exact target

The fixed-lane study couples submission, validation, publication and outcome to one sampled edge. It explicitly permits no submission when the edge sees zero or multiple active lanes. Its positive histories require completed management, replacement, stale-lane denial and current continuation. Its implementation also publishes raw sampled outcome flags. The construction below retains the semantic alphabet, every finite sequential history of resolved submissions, the no-effect meaning of denial, and the option for contested offers to remain unsubmitted. The selected profile permits temporary unavailability for protected reads. Exact response to pin waveforms, the sampled edge at which live lane counts are registered, a total read at every instant and the disappearance time of an outcome pulse would be stronger interface contracts. [Fixed ingress](https://github.com/rock-solid-sites/ASES/blob/ac9d128e984dddecbbf08c810a9cfc53e9754ac9/docs/research/kernel-0/Kernel-0-Ingress-Reduction.md#realization-and-exact-correspondence)

The earlier [parametric whole-effect proof](https://github.com/rock-solid-sites/ASES/blob/00086d1722a22b481daa834b1e2b0f1a2d3e2b9e/docs/research/kernel-0/Kernel-0-Generalization.md#p2-whole-effect-independent-of-field-count) assumes an atomic whole encoding replacement. The present construction removes that operation by restricting observation and access during local work. It retains the protections explicitly listed below.

## Construction by local exclusion and completion

For one interaction domain, fix a closed set of effect and observation paths, an initialized and surviving local holder, and a fixed transition law. Model a submitted event as capture of one completed protected offer. Origin comes from its fixed lane. The capture binds the proposal and any required attribution. Until that act an offered request may cease to be eligible for selection. After it the holder has everything necessary for resolution without further executor cooperation.

1. A protected admission cut gives the holder exclusive access to the affected view. Every use of that view, including a consequence-triggering reader, passes the same exclusion boundary. Previously enabled uses have either made a complete old observation or finished any effect that needs the old authority. Alternatively, a continuing use holds immutable old data and its contract expressly permits historical observation.
2. The holder resolves the whole captured offer under the current predecessor values. Guard, effect and reply are calculated from that view or an established sufficient projection. No conflicting transition can intervene on the support.
3. The holder installs the required successor under exclusion. Different data fields may settle in different causal steps. Completion evidence must be bound to the actual installed image, not an earlier calculation or unbound ready assertion. A denial leaves the state unchanged.
4. A local publish event, enabled by completion, reopens the paths to legal use and makes the resolution available under the chosen reply contract. If opening propagates through local gates at different times, all enabled paths already have safe new data. Availability may vary by path. If a later reader may directly reach an unwritten field, this construction fails.

This construction serializes one interacting domain. Within an exclusion interval the mathematical abstract state can still be old even if field updates have overwritten it, since no protected use can observe that interval. The model retains old state in its proof projection, which is ghost information if the holder cannot fail and resume partially installed state. Holder failure or rollback would invalidate that assumption and need a separately justified boundary. The candidate, captured attribution and completion stage may cost operational storage or circuit state. This is a removal of the global clock and full-image atomic data movement **under the stated event contracts**, with additional local completion and exclusion. It is no claim of a lower total gate count.

For every finite execution, erase capture and staging steps from the resolution trace. Before each publish the abstract predecessor equals the last published state. The exclusive capture stores exactly one request and uses that predecessor. The publication yields exactly the reference successor and labelled reply. All successful inspections have the current abstract value. Conversely, for every finite list of proposals, performing the three moves for each in order reaches every sequential reference resolution, including denials and committed stutters, as long as the inputs and completion moves are physically available for that run. This does not require fairness, duration measurement or oscillator advancement. An indefinitely delayed internal or external action can prevent occurrence. The no-all-deny positive control is existence of all those finite lifted schedules, not a guarantee that any schedule runs on its own. [Lean model](proofs/EventDriven.lean)

Independent holders have independent causal events when the support and cross-domain order criterion applies. An observer that can detect a partial joint effect makes those holders interact for that effect. A shared request must be represented once in the order argument. Per-holder readiness alone cannot validate such a request.

## What must count as completion?

The proof uses phase-owned observations and causal acknowledgements. A wire-level candidate is an offer whose field latches can attest completion in the same local phase and remain fixed through capture. This can use an enforced monotonic data phase followed by a reset phase whose completion is also acknowledged before reuse. Independent bit arrivals are harmless only if their values are bound to the same offer. A receiver seeing ready before a late data field, or values from two phases, violates the premise. A raw caller-controlled ready bit does not prove completion or source non-confusability. Either a protected mechanism enforces the field/phase contract, or the grammar defines the actual sampled values as the submitted event and proves the required correspondence to its producer. Labels and phase aliases alone supply no physical evidence.

Consider moving a ready event ahead of capture without retaining or holding the payload. With the old pair offer encoding 00 and the replacing offer 11, a torn capture can admit 01 and produce a different valid successor. Consider publishing before the last destination field has settled. A protected observer may read (1,0) during (0,0) to (1,1), even though (1,0) is a valid state. Closing a gate blocks only newly arriving users. If a user passed before closure and later reads a changed field, exactly the same torn observation can escape. A drained boundary, protected copy, immutable pin, or validation with a fail-closed use cut is needed for the stated observation profile.

Choose the point of loss carefully. An incomplete lane offer that never acquired the domain exclusion cannot hold the domain closed. If the caller owns the exclusion after capture and can disappear before releasing it, the successful continuation class can fail. In this construction the surviving holder owns all internal progress after capture. A physical implementation still needs evidence that loss cannot pin the holder or keep other offers from ever being selected in the required positive loss cases.

## Contention and the limit of local silence

A local receiver cannot use silence to distinguish an absent remote offer from one already active but not yet delivered, when the latter has arbitrarily long delay and neither produces further local evidence before the decision. Take a positive single-offer execution in which the receiver submits after a finite local prefix. Extend the same prefix by a remote offer whose first observable consequence comes later. A deterministic receiver makes the same decision. If the contract forbids that decision because the remote offer was already present elsewhere, it fails on one of the two histories. This argument applies to physical presence at a remote location. If the contract defines an offer by a protected local admission event, the delayed occurrence is not yet within the collision set, and the counterexample's premise is absent. Structural non-overlap, trusted bounded delivery, a causal closure acknowledgement, and an interface permitting no resolution under ambiguity are distinct ways to change the premises. No bounded arbiter latency or metastability result is inferred from this example.

For the positive comparison, provide a unique complete offer, move it to the protected domain, allow completion and then present the next one. Overlap can remain unresolved where the interface permits it. Establishing exact simultaneous-source waveform equivalence would be a distinct question. This preserves the useful sequential Kernel-0 histories without demanding that a clockless device classify globally simultaneous requests.

## Admission decision and discriminator

Actual asynchronous realization remains **BLOCKED for execution pending admission**. The parent decision is whether a local completion/exclusion boundary genuinely removes the synchronous timing assumption for the declared protected interface without losing required continuation. The cheapest implementation discriminator would hold the existing bounded law and use only one positive whole pair effect, one denial, and the corresponding malformed/withdrawn offer. Inject independent delays around data completion and output observation, include a previously enabled reader, and test executor loss on each side of capture. Compare completed effects and outcomes to the pinned oracle. A stale completion from a previous phase, early reopening, post-capture requester-dependent loss and always-idle behavior are negative controls. Positive success would support only the exact fault/delay model and observed paths. Negative evidence would locate one missing or unnecessary premise. Inconclusive evidence leaves the physical claim open. An exact resource envelope, implementation/model revision and required independent admission have yet to be authorized. The deductive next step is to remove reader exclusion where reuse is structurally safe.
