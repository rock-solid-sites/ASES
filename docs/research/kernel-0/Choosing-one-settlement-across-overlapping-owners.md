---
title: Choosing one settlement across overlapping owners
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Selecting-a-partial-settlement-under-uncertainty.md
  - docs/research/kernel-0/When-separate-checks-prove-one-legal-effect.md
  - docs/research/kernel-0/substrate-reduction/Ordering-overlapping-supports.md
  - docs/research/kernel-0/Publishing-through-a-common-visible-effect.md
last_updated: 2026-12-01
---

# Choosing one settlement across overlapping owners

Overlapping owners can construct a common exact settlement from local tables and their supported shared choices when the scopes form a join tree. The evidence needed at a boundary depends on whether the recipient must answer every later shared choice or already knows the proposed choice. Pairwise agreement on the tables can fail even on scopes that guarantee coherence for local total orders.

## Separate the settlement rule from its search

Fix one accepted obligation and a finite set of variables describing its candidate settlement, such as whether each named part remains owed. Every owner $i$ constrains the variables in its scope $S_i$. In possible history $h$ its table $A_i(h)$ contains the local rows it can lawfully support. Assume the reference accepts exactly the assignments whose restrictions all satisfy the actual owner tables. Include any ordering, shared capacity or effect-side constraint in that factorization before using it. A missing joint constraint can invalidate the factorization even on a coherent cut. [Exact factorization at the effect boundary](When-separate-checks-prove-one-legal-effect.md)

For the nonempty history set $H$ still compatible with the recovery evidence, define $R_i=\bigcap_{h\in H} A_i(h)$. A globally safe plan satisfies all $R_i$. This follows by commuting the universal conditions over histories and owners. It does not require $H$ to factor into independent worlds. An owner using a conservative superset of its feasible histories may provide a safe smaller table. It then needs a separate completeness argument to conclude that a missing plan is impossible.

In the rest of the comparison the $R_i$ are given for the same bound decision. Their support stays valid until the protected use or is checked at that use. A row describes a lawful option under the named reference. The eventual choice and its authority remain separate operations.

## Build a common witness across a tree

Suppose the scopes have a tree with the running intersection property. For each variable, the scopes containing it form a connected subtree. Choose any root. For an edge from child $i$ to parent $j$, the intersection $S_i\cap S_j$ contains every variable the child subtree shares with its exterior.

Each leaf reports the projection of its table onto that intersection. Each internal owner first discards any row whose restriction to a child's intersection does not appear in that child's report. It projects the remaining rows onto its parent intersection. At the root a surviving row exists exactly when a common safe plan exists. Starting from such a row, choose a supporting child row for its specified intersection, and repeat towards the leaves.

The invariant is that each report is exactly the set of shared assignments extendible to every table in its subtree. It holds at a leaf by projection. For the induction, an extendible row has a matching report from each child. Conversely, choose a witness from each child for a matching row. Any variable shared by two child subtrees also occurs in the parent row, so their witnesses agree there. They therefore combine with the parent row into one extension. This proves exactness and constructs the whole witness. The chosen rows bind the same shared values even when their owners have several local alternatives.

## Two limits on replacing joint reasoning

Consider four binary variables $a,b,c,d$ and one scope for every triple. Require $c=a\oplus b$ in $abc$ and $d=a\oplus b$ in $abd$. Require $c\ne d$ in both $acd$ and $bcd$, allowing their other bit to vary. Each pair of tables has identical projections onto its intersection. In particular both tables sharing $cd$ permit the same unequal pairs. All other shared pairs are unconstrained. The first two tables force $c=d$, so there is no joint plan. Even the complete pair graph with every triangle covered fails for these general tables. The [local-order result](substrate-reduction/Ordering-overlapping-supports.md) concerns a different condition on strict total orders.

For one tree edge, suppose a fixed pre-query summary of the child must support an exact later feasibility answer for any of $m$ shared assignments. The supported subset is sufficient. If two different supported subsets share a summary, ask about an assignment belonging to just one. Equivalently choose an exterior table forcing just that assignment. The correct decisions differ. When arbitrary child subsets are possible this requires $2^m$ summary values, including the empty subset. If the parent first provides one exact shared assignment and the child can check it, one qualified yes/no reply suffices for that query. That changes the observation order and the service obligations. The construction gives a boundary relation, with its representation selected for the actual query contract.

## Consequences for a continuing Work Unit

Replacing a subtree with the same set of supported boundary rows preserves feasibility for every exterior constraint in this profile. Private choices can differ if future observers and already accepted obligations depend only on the shared assignment. An exact historical private result, promised availability, or an obligation already bound to a particular internal row needs its own preservation proof or belongs in the exposed boundary. Independent existence of a plan cannot choose all owners' actual commitments without their agreement on the same selected shared values.

The result concerns a common admissible choice. A protected selection can bind that choice as one continuing obligation, followed by guarded deliveries. If the reference exposes one atomic current change across those deliveries, both in-place and immutable realizations still need the corresponding [common observation cut](Publishing-through-a-common-visible-effect.md). Local table membership does not establish the cut or the service of the selected parts.

These are hand deductions for finite factorized tables with a protected use contract. The cheapest discriminator is the four-triple family with exact matching overlap projections and an empty joint plan. A positive control uses two scopes with a nonempty shared projection and checks the actual chosen row on both sides. A separate use-cut control withdraws a local row between proof and effect to test the protected binding premise.
