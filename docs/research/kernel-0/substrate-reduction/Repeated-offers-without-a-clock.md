---
title: What distinguishes consecutive clockless offers?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Self-delimiting-offers.md
  - docs/research/kernel-0/substrate-reduction/Event-driven-boundary.md
last_updated: 2026-11-29
---

# What distinguishes consecutive clockless offers?

Self-delimiting data can remove a separate ready wire. Reusing the same rails still needs evidence of separation between successive occurrences. For monotone return-to-zero signaling, two local causal acknowledgments suffice even with arbitrary cross-wire delays. A stopped source can remain stuck on its own lane without owning the shared admission boundary.

## The weakest claim being refined

Use fixed protected lanes and the [antichain capture grammar](Self-delimiting-offers.md). Each legal offer asserts a chosen nonempty set of initially zero rails. Each rising or falling indication occurs once per phase. Delays on different rails are arbitrary, with the transitions on each individual rail delivered in order. The receiver recognizes one complete current support, and the environment permits overlaps between phases on different lanes. A correct source and receiver may progress by their local causal events. No bound on event delay, scheduling fairness or positive delivery after executor loss follows.

The new issue is reusing the data rails for a later offer on the **same lane**. An isolated untimed code does not guarantee safe reuse. The following construction uses the idea of a four-phase return-to-zero handshake, with Kernel-0's submission, resolver custody and authority explicitly assigned. [Sparsø, *Introduction to Asynchronous Circuit Design*](https://orbit.dtu.dk/en/publications/introduction-to-asynchronous-circuit-design/)

## Two causal boundaries suffice

1. The source chooses one symbol for this phase and drives only its asserted rails. It does not withdraw any of that symbol's rails until it observes the receiver acknowledge complete capture.
2. The receiver reaches a whole support for one symbol, captures it and binds the offer's lane and phase. Under the antichain grammar there cannot be a future first rise for another rail of that same symbol. The receiver may now acknowledge capture. Capture is distinct from commitment. If the receiver treats this as submission, it takes custody of the complete envelope and does not depend on another source action to resolve it.
3. After observing that acknowledgment, the source withdraws the asserted rails. The receiver waits for the full return to zero after its earlier complete capture. It issues a clear acknowledgment only then.
4. The source starts the next offer only after observing clear. The receiver can rearm using its local clear event. Until a new phase is admitted it consumes no further offer from this lane.

The first acknowledgment makes every asserted rail visible at the receiver before its falling event can be initiated. Monotone withdrawal plus receipt of clear ensures every such falling event has reached the receiver before any next-phase rising event can be initiated. No positive arrival of the next phase can coexist with a high left over from the prior phase. Induction preserves phase separation for arbitrary finite repetitions. Ordinals in the proof certify causation and have no runtime timekeeping interpretation. No shared clock or fixed relative delay between data rails is used.

Receiver ready, consumed and clear are logical phase distinctions. They can be encoded in an acknowledgment's level, a local state holder or intrinsic single-use structure. Repetition of the same visible symbol needs some physical event marking the distinct occurrence. Otherwise one authorized flip and two consecutive authorized copies of the same flip can have identical receiver observations but different required final values. Independent physical data paths can remove the reuse problem when each is permanently used once. They retain occurrence choices in physical structure and only cover a finite number of events per finite stock.

## Minimal negative controls for this mechanism

**Withdraw before capture.** Choose a two-rail symbol. Under per-rail delivery order it remains possible to receive high and then low of the first rail before the high of the second rail. No sampling of current levels finds the complete symbol, even though each transition was delivered. A different detector could retain additional arrival events, but it would have to prove their phase association. The simple level recognizer needs the hold guarantee for the claimed positive behavior.

**Start again before observed clear.** Let the legal weight-two symbols be AB, BC and AC. Capture AB, start its withdrawal, and initiate BC before the receiver has learned that AB is gone. Deliver the old B fall, the new C rise, and delay both the old A fall and the new B rise. The receiver sees AC, a legal third symbol. This trace respects the order on every individual rail. A receiver that rearms too soon can capture the wrong offer. A receiver that insists on an all-zero interval can remain stuck if new C instead arrives before the last old high is withdrawn, and the source holds C until capture. All transitions already due can have been delivered. A genuine reset acknowledgment, separately protected phase identity, or provably disjoint channels changes the construction. Absence of any of those conditions is not a general impossibility for alternative phase encodings.

**Require a dropped source to release the shared domain.** A partial symbol can remain asserted forever after executor loss. If recognition waits without owning the common holder's exclusion, completion of unrelated ready lanes remains possible. A captured offer must be fully detached from that source if executor loss is to leave a legal old-or-new authoritative trace and still admit required successors. Source-level rearm may be permanently stuck on the old lane without forcing the holder to wait for reset. Fixed fresh lanes and their no-reuse premise make the positive replacement histories possible in this loss profile. If a collector waits for every lane to reset before selecting any, it reintroduces the stopped source as a common progress dependency.

## Trust and what counts as physical evidence

This is event-level sufficiency. It assumes authentic binding of transmitted transitions to a phase, complete mediation of actual effect paths, and correctness of receiver completion observations. Physical implementations need a declared gate and delay model. In particular, removing periodic clocking does not prove that arbitrary wire forks, feedback and completion observations behave ideally, or that an output resolves within a fixed time. General delay-insensitivity limitations explain why the concrete component and wire assumptions must be inspected rather than inherited from the word “asynchronous.” [Martin, *Limitations to Delay-Insensitivity in Asynchronous Circuits*](https://authors.library.caltech.edu/records/gwkvs-p4122)

[RepeatedCapture.lean](proofs/RepeatedCapture.lean) checks the causal separation inequality, the equal-observation obstruction and the three-rail mixed-symbol control. The proof gives the exact effect edges for the prospective trial in the local-event report. No physical implementation or fault injection was launched.
