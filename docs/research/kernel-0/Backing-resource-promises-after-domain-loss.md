---
title: Which resource reservations can be honored after a domain loss?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/When-reservations-need-specific-resource-backing.md
  - docs/research/kernel-0/Binding-early-reservations-for-several-futures.md
  - docs/research/kernel-0/Which-quorums-can-recover-owner-selection.md
last_updated: 2026-11-29
---

# Which resource reservations can be honored after a domain loss?

An allocator can preserve its ledger through a failure and still be unable to fulfill the reservations that survived. The test is whether the remaining compatible physical slots admit a common assignment under each declared loss. When reassigning is allowed, this can be tested without reserving one separate spare for every initial holder. [Late backing](When-reservations-need-specific-resource-backing.md) · [Irrevocable early choices](Binding-early-reservations-for-several-futures.md)

## Independent slot failures

Fix a set R of outstanding indivisible unit reservations with eligibility sets N(r). Assume the completed loss is known before the allocator binds these reservations and that a legally protected matching can be installed. Fixed earlier allocations are already accounted for. For any nonempty subset S⊆R write N(S) for the union of its compatible slots.

All such reservations can be assigned after **any** loss of at most f independently identifiable slots exactly when

```
|N(S)| >= |S| + f     for every nonempty S.
```

Sufficiency follows from Hall's condition after deleting at most f neighbors of any S. For necessity take a deficient S and lose min(f,|N(S)|) of its neighbors. The residual set is smaller than |S|. This failure and S form an explicit witness. A globally adequate free-slot count or an adequate minimum for each individual reservation does not imply the subgroup conditions.

For a named failure family F in place of arbitrary atomic losses, the exact condition is

```
|N(S)| - max_{U in F} |N(S) intersect U| >= |S|    for every nonempty S.
```

Here U is the set of slots actually lost in one failure scenario. The quantifiers over S and U commute, since the condition must hold for all pairs. Matching can be recomputed independently for each allowed known scenario. This is a recourse promise, not one assignment that will remain valid in every scenario. [Hall's condition](https://doi.org/10.1112/jlms/s1-10.37.26)

## Which failure-domain descriptions change the answer?

If failure domains form a partition, and any f of them may fail, compute the worst lost neighbor count of each S by summing the f largest numbers of its eligible slots in the domains. For example if two reservations can use the same two slots in domain A and a third slot in B, they tolerate losing any single slot. They cannot both be served after losing A. Choosing a set of independent endpoints by nominal count would miss that.

Overlapping possible outage groups give a different problem. Even for one reservation able to use every slot, deciding whether it always remains serviceable after the loss of at most f named groups is coNP-complete when any set of f groups can fail and a slot is lost if any selected group contains it. Given a SET COVER instance, use its elements as slots and its subsets as the overlapping outage groups. A failure leaving no slot exists exactly when the groups can cover the universe within f choices. A covering failure is a polynomially checkable certificate. This scope uses an explicitly defined union of group footprints, not a model of how real outages correlate. If possible joint losses are already listed, one can check them directly without that search. [Karp, *Reducibility Among Combinatorial Problems*](https://www.cs.umd.edu/~gasarch/BLOGPAPERS/Karp.pdf)

## Physical allocation, continuity and witness retention

Recovery must know which physical losses actually happened, which earlier bindings still hold, and which old ingress paths can no longer use a supposedly spare resource. Treating genuinely unavailable slots as ready can give a correct matching in the wrong graph. Conversely, exact recovery of who owns which slot does not promise that the remaining neighbors are enough. A contract that must retain the identity of an already materialized slot is stronger than a contract allowing transfer to another slot. Independent restoration of separate ledgers can also assign the same new backing twice unless the effect owners prove non-overlap.

**Disposition.** Compare resource placement against the declared failure family and genuine rebind authority. The [Lean proof](proofs/RobustResourceBacking.lean) checks the exact count against arbitrary losses of a nonempty neighborhood demand and the largest-domain reduction for one partition-domain loss. Lean 4.19.0 verified both. The graph, complexity and operational arguments are deductive. No resource experiment or provider assumption was added.
