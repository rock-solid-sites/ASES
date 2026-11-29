---
title: When can conflicting lanes act without shared evidence?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Ordering-overlapping-supports.md
  - docs/research/kernel-0/substrate-reduction/When-physical-effects-can-merge.md
  - docs/research/kernel-0/substrate-reduction/Event-driven-boundary.md
last_updated: 2026-11-29
---

# When can conflicting lanes act without shared evidence?

When two conflicting effects are each required to succeed in isolation, a substrate cannot promise both isolated decision paths under arbitrary cross-path delay if it gives each path only private observations. A proof can require some shared fact or protected dependence without requiring a global clock, a priority arbiter, or success for every contender.

## The portable counterexample

Use the pinned coupled profile, with x=y=0 and two protected workers holding the appropriate X and Y rights. Their requests set x=1 and y=1. Each commits alone. Exact reference semantics forbid two commits in either order, because the second update would result in x=y=1. The two operations have disjoint data writes. Their validity supports intersect because each effect's guard includes the invariant relating x and y. The [merge result](When-physical-effects-can-merge.md) already rules out applying the two effects from the same snapshot. This investigation asks when a substrate can remove *all* coordination on their actual paths while keeping the two successes.

Consider competing physical paths A and B. Suppose each can reach and expose a commitment in a finite local history when only its request is present. Assume each history up to the effect is compatible with a combined execution in which the corresponding local observations are identical, including causal acknowledgments, timeouts, and any actual uses of permissions. This condition holds in a simple split system with separate effect paths, no shared non-forkable admission evidence and arbitrarily delayed cross-path signals, if each path is required to proceed before receiving evidence from the other. Compose those prefixes delaying any cross-path observation until after both commitments. Then A must make its isolated decision and B must make its isolated decision. The combined execution contains both effects. No permitted reference order explains it.

The proof only needs one pair of compatible successful histories. It applies also to a randomized process whose allowed choices include that pair if the claim forbids *all* bad concrete histories. Timing can matter if a trusted bound makes the combined execution impossible. Assuming progress from elapsed time in a model with arbitrary delays does not supply that bound.

## Scope of the lower bound

At least one premise must change. A protected fact can make a chosen positive prefix unrepeatable on the other path. For example, both effects may consult a single locally consumed permission before use, a static physical constraint may stop both paths from being simultaneously capable, or a common sink may admit one effect before deciding on the other. A live value that merely reports “the other path seems idle” without excluding delayed effect is insufficient. A shared record whose state can fork or whose indication the paths can ignore gives no such dependence.

A weaker progress profile can leave one or both attempts unresolved when the required evidence is absent. This does not require any total contention order. But the safety construction still needs to show that neither of the contradictory effect paths independently proceeds in the indistinguishable combined run. A local gate or physically mediated offer capture is enough where the conflicting paths actually meet. Independent domains can remain outside that gate. The [overlap criterion](Ordering-overlapping-supports.md) separately addresses composition of multiple local orders once the actual local observations are bound.

There is no requirement to hold a specific lock or comparison as a runtime object. Physical exclusion before creation of a proposal can discharge the same obligation. If that exclusion prevents one of the two isolated positive histories from the same starting state, however, the comparison has changed. Conversely, if the model promises only legal observable effects and no success under conflict, opposition still needs honest occurrence attribution. Calling one real commitment a discarded request cannot recover the reference trace.

[ConflictIndistinguishability.lean](proofs/ConflictIndistinguishability.lean) proves the local-observation contradiction and the exact coupled-pair controls. Physical composition of isolated prefixes is an explicit premise of the written construction. No timing, arbitration or independent hardware was exercised.
