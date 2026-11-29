---
title: When can several resolved effects share one physical update?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Ordering-overlapping-supports.md
  - docs/research/kernel-0/substrate-reduction/Event-driven-boundary.md
  - docs/research/kernel-0/Removing-order-between-work-unit-effects.md
last_updated: 2026-11-29
---

# When can several resolved effects share one physical update?

Some simultaneous offers can share one physical publication without an arbiter choosing an order. The updates themselves must combine to the correct whole result, and each attributed decision must have a legal serial explanation. Commutativity of complete sequential transitions does not by itself imply that independently computed writes can be merged.

## A counterexample to merging stale assignments

The existing [adjacent-swap result](../Removing-order-between-work-unit-effects.md) characterizes when given sequential effects can swap while preserving their labelled replies and final state. That does not justify performing both calculations from the old state. In the pinned independent profile choose two eligible lanes with X rights, work bit x=0, and two distinct authorized flips of x. In either sequential order both commit and the final x is zero. If each path instead reads the old x and emits the write x=1, coalescing the two identical writes ends at one. Both proposed replies would describe commits. A serial explanation for those replies and the final state does not exist. The shared storage location, parallel calculation and whole reference effect are all part of the counterexample.

Two identical **set** proposals have a different property. Committing either one makes a subsequent identical set a committed stutter if its permission is unchanged. A physical write of the value once can represent both abstract commitments. If both replies are promised, the attribution still requires distinct captured events. An opaque pulse cannot count twice as two independently identified offers.

## An exact condition for merging fixed contributions

Let authoritative state have an associative, commutative and idempotent merge operation, written ∨. Model each proposed effect e as a fixed contribution d(e), supplied by the captured offer, and a state-dependent decision C(e,s). If it commits, the exact successor is s∨d(e). If it denies, the state stays s. Include the entire scope, required observation and postcondition in this reference decision. An attempt to realize a flip by a fixed contribution would already fail this hypothesis.

At a common observation s₀, resolve each captured offer tentatively according to C(e,s₀). Suppose all captured offers overlap at the relevant boundary and their whole observable result is the merged state and per-offer outcomes. A separate assumption prevents observers from treating partial physical propagation as a completed whole effect. For every predecessor subset S and remaining offer e, form

```text
s(S) = s₀ ∨ join {d(i) | i in S was accepted at s₀}.
```

Every ordering is a legal explanation for the common-snapshot replies and merged effect **if and only if** each remaining e has C(e,s(S))=C(e,s₀) for every such predecessor subset. Sufficiency follows by induction through any permutation. Necessity follows by selecting a permutation that runs S first and e next. Under the requirement that its replies match, the state before e is precisely s(S), so disagreement at e is impossible. This gives a static proof obligation, not a prescription to enumerate subsets during a transition.

When only **one** order has to explain the concrete result, the condition can be weaker. If false decisions leave the view unchanged and every initially true guard stays true under any sequence of accepted contributions, place tentative denials first and acceptances afterward. This supplies a witness for the merged result without requiring a computed or recorded denial-before-commit sequence. It applies when no real precedence inside the batch contradicts that order and when any intermediate authoritative observation has a compatible cut. If a caller receives an earlier commitment before a later denied request begins, it may force the opposite order. An upward-closed guard can become true after an earlier contribution, making that denial invalid. Observed precedence has priority over a convenient proof ordering.

## Structural case and mechanism accounting

A finite add-only bit image can merge simultaneous independent `set-one` contributions by Boolean OR. If authorizing those contributions uses fixed lane predicates unaffected by the merged writes, both directions of decision stability hold for the batch. Any active requests for the same bit contribute idempotently. No runtime agent is needed to discover which accepted request should be applied first. Requiring exact finite success histories still includes proving that each relevant event can physically occur and be attributed.

One independent storage cell can switch without a whole-image publication barrier when each event and every protected observation involves only that cell. A composite event updating several cells adds a joint observation obligation. A declaration of merged semantics does not turn a transient partly installed contribution into a valid state. When the stored lattice is observed through an immutable selector or local completion barrier, the observer can see only legal cuts. That is a separate mechanism and may still be required.

The bounded catalog has operations that do not fit this family. Ordinary overwrite, coupled work and precise rights restriction may retain decision relations that preclude simultaneous merge. In particular, two incomparable `restrict-to` requests from the same rights image cannot both claim to succeed merely because bitwise intersection would be a smaller legal mask. After one restriction the other target may demand a removed right, and the pinned contract requires denying it. The physical merge is a possible reduction only for the matching operation profiles.

[MergedEffects.lean](proofs/MergedEffects.lean) proves the exact ordered replay relation between common-snapshot replies and prefix guard agreement, and checks the repeated-flip counterexample. The commutative merge construction and one-order corollary are deductive. No circuit, simultaneous test, or physical publication was run.
