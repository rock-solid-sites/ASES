---
title: When must a reservation name its physical backing?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Conservation-under-authorized-resource-conversion.md
  - docs/research/kernel-0/Disconnected-resource-allowances.md
  - docs/research/kernel-0/Transferring-and-reclaiming-resource-allowances.md
last_updated: 2026-11-28
---

# When must a reservation name its physical backing?

A Work Unit can sometimes reserve service before deciding which physical slot will supply it. An exact aggregate balance is insufficient when different requests can use different slots. Even a feasible complete assignment can become impossible when one owner chooses a locally eligible slot without accounting for commitments to others. This study gives exact tests for both a coordinated and a freely choosing realization. [Capacity conservation and distinct backing](Conservation-under-authorized-resource-conversion.md)

## A protected assignment can be made late

Fix a finite set R of outstanding protected reservations, each for one indivisible unit. Each names a set N(r) of compatible physical slots. Existing materialized allocations remain pinned. Remove their slots from the available universe and all candidate sets. Assume each remaining slot can serve one reservation, eligibility is stable at the decision, and choices for other unrealized reservations may be rearranged without having promised any of them a particular slot.

A complete assignment exists exactly when the bipartite graph with edges r→u for u in N(r) has a matching saturating R. Equivalently every S⊆R must satisfy |∪ N(r), r in S| ≥ |S|. A class of reservations with too few jointly compatible slots is a checkable failure certificate. One protected allocator can carry a matching as a provisional plan. When adding a fresh request, start at that unmatched vertex and find an alternating path to an unused slot. Reassigning along the path preserves all earlier obligations. If no such path exists the reachable request set and its neighboring slots give the deficient class. An implementation need not expose or pin the provisional plan, but the admission and materialization decisions must share a coherent locked view or an equivalent enforced invariant. [Hall, *On Representatives of Subsets*](https://doi.org/10.1112/jlms/s1-10.37.26)

When a particular choice r→u becomes irrevocable, exact feasibility then means that edge belongs to some complete assignment of the previous problem. Test it by deleting r and u and checking the residual matching. It can be legitimate to accept the abstract reservation while later rejecting an otherwise eligible choice of backing. A valid cached matching can act as a positive control only while its live slots and constraints remain the actual ones.

## Exact condition for any locally eligible choice

Now require that owners can materialize reservations in any order using **any** eligible slot not already used, with no reassignment of a materialized result. A policy that relies on a chosen order of arrival cannot provide this contract. Assume any partial matching of the original eligibility graph can arise by making its choices first. For every r, form a bipartite graph from the physical slots N(r) to the **other** reservations which can use them. There is a reachable dead end for r exactly when this graph has a matching covering all slots in N(r).

- Given such a matching, let those other owners take their matched slots first. Those choices are all locally valid and exhaust r's choices before r acts.
- Given a dead end, each of r's allowed slots was taken by a distinct other owner. Their assignments witness the matching. If r had no allowed slot initially, the empty matching witnesses immediate failure.

Thus checking one matching per reservation is enough to certify the universal greedy contract without exploring permutations. When a covering matching exists, it is a short certificate of which valid choices must be constrained. When none exists, Hall supplies a subset of slots in N(r) for each r with fewer eligible other owners than slots. That many slots cannot all be occupied by the other owners. This result assumes arbitrary locally valid materializations and stable compatibility. A deliberately restricted dispatcher can instead prove a weaker reachability statement.

Take two reservations with allowed sets {1,2} and {1}. The complete assignment takes the first at 2 and the second at 1. Binding the first to 1 is locally valid and leaves the second with no backing. The same counterexample works with exact total capacity and distinct, correctly represented physical identities. The first reservation can remain unbound if the eventual joint decision respects the matching, while allocating by independent owners needs a stronger guarantee or restricted disjoint rights.

## Recovery and modeling boundary

The atomicity obligations differ. A durable claim that names a physical slot needs current ownership, capacity and exclusion at that slot. A durable claim that leaves the slot open needs the compatibility sets and prior pinned choices to survive or be reconstructed. A restart that restores an earlier flexible matching while losing which choices were materialized can double-assign backing. Old callbacks and process-exit counters do not by themselves prove that any pinned slot is reusable.

For counts of interchangeable units, the model can use separately named slots or a capacitated matching. Requests for simultaneous bundles, contiguous extents, correlated provider availability or coupled failure constraints do not automatically reduce to unit matching. Reserving a resource envelope is also separate from guaranteeing that the holder will get a scheduling turn. [Protected resource transfer](Transferring-and-reclaiming-resource-allowances.md) · [Shared scheduling](Composing-owner-progress-under-shared-scheduling.md)

**Disposition.** A design that keeps reservations flexible can prove joint assignment viability, or restrict each owner's choices enough to make local materialization sufficient. A design requiring every authorized choice can use the blocking-matching discriminator above. The argument does not select a resource allocator or model actual machine availability. An executable comparison awaits a concrete resource and its own admission.

## Mechanized obligations

The [Lean proof](proofs/GreedyBacking.lean) checks the per-request blocking characterization for abstract matchings and the two-reservation counterexample. Run `lean docs/research/kernel-0/proofs/GreedyBacking.lean` on Lean 4.19.0. Both theorems checked with standard axioms. Finding a concrete matching and establishing eligibility of actual resources remain independent.
