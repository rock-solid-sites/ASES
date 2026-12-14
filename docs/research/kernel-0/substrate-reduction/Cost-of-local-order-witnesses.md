---
title: Cost of local order witnesses
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Ordering-overlapping-supports.md
  - docs/research/kernel-0/substrate-reduction/Retained-evidence-for-order-queries.md
related_documents:
  - docs/research/kernel-0/substrate-reduction/Independent-progress-and-joint-acquisition.md
last_updated: 2026-12-01
---

# Cost of local order witnesses

A family of local histories can be made to imply a common order by adding protected order comparisons. The minimum number of newly compared pairs is the minimum chordal fill of the original interaction graph, if separate three-event witnesses are available. Imposing a tree of local scopes can require much larger individual witnesses even when triples suffice for the underlying order guarantee.

## Decision and abstractions

The [overlapping-support criterion](Ordering-overlapping-supports.md) proves that compatible local total orders always glue exactly when their pair graph is chordal and each triangle is contained in one local scope. The design question here is how much extra witness structure suffices if the original supports cannot be dropped. Compare a bound on newly ordered pairs, a bound on each witness size, and a separate architectural desire for a tree of scopes.

Use a finite set of distinct accepted occurrences and an original family of scopes, each with a local strict total order. All scopes agree on the order of common occurrences. A new scope supplies another actually enforced or observed consistent total order. Adding a declared scope without implementing how it obtains that consistent order does not satisfy the premise. Fix the static all-compatible-histories requirement of the earlier theorem. A particular reachable reference can have weaker requirements where extra event constraints rule out its bad orders.

## Minimum additional pairs

Let G have an edge for each originally co-observed pair. Any successful augmentation produces a chordal supergraph H by the necessity direction of the structural theorem. Hence it must add at least as many distinct edges as a minimum chordal completion of G.

Conversely, choose any chordal completion H. Keep the original scopes. Give every new edge a two-event witness and add a three-event witness for each triangle of H not already contained in an original scope. These triangles use only edges already in H. The augmented pair graph is H and every triangle is covered. The structural theorem proves the orders glue. This attains the minimum distinct new-pair count with a minimum fill, without enlarging any original scope and without adding a witness of more than three events.

For a fixed H, if all **new** witnesses are limited to size three, their exact minimum number is also determined. Each triangle missing from the original scopes needs its own new three-event witness. Those forced witnesses can cover some new edges. Each remaining new edge needs a two-event witness, because a three-event witness not among the missing triangles would use a triangle already contained in an original scope. Count the missing triangles plus those remaining new edges. When larger new witnesses are permitted, one can cover several triangles and the count changes.

For example, a four-cycle of two-event scopes needs one fill edge. It then has two triangles and neither was covered originally, so two triple witnesses suffice. With only the fill edge and no triple witnesses an uncovered cyclic triangle is still possible. This separates the pair count from the structure that makes its observations consistent.

## Requiring a scope tree is stronger

Suppose instead that the proof architecture requires a tree of scopes with the running intersection property: the scopes containing each event form a connected subtree. Require every original scope's events to be contained in some new tree bag, so its original order can be preserved there. The minimum possible maximum bag size is the treewidth of G plus one, by the usual definition of a tree decomposition.

The forward direction follows because the bags cover each occurrence and each original edge, with connected occurrence subtrees. For the converse, every original scope is a clique of G. Its event subtrees in any tree decomposition intersect pairwise, since every original edge is covered by some bag. Pairwise intersecting connected subtrees of a tree share a node. To see this, root the tree and choose the deepest of their topmost nodes. Intersection with its subtree forces each other subtree to contain that node. Hence an entire original scope is contained in a bag of a minimum-width decomposition. Agreements on overlaps then glue by the earlier leaf-merging argument.

For G complete on n events, a scope tree must have one bag containing all n events. Pair and triangle witnesses already suffice for the weaker existence of a common replay. They can all be at most three events in size. This rules out inferring the need for a large protected group solely from a wide tree decomposition, unless the tree-shaped proof architecture is part of the requirement. A large number of small witnesses may cost more work or reveal more comparisons. The proof places no order on that trade-off.

## What this does and does not remove

The count does not require publishing an actual global total order. A legal replay can be derived from verified local order evidence. If the service promises exact comparisons absent from the derived order, the [order-query information bound](Retained-evidence-for-order-queries.md) still applies. A proof of local compatibility also does not authorize an effect, enforce fresh capture, or guarantee independence of operation progress. Logical write protection may require a shared admission resource even where a triple certificate suffices to audit ordering.

**Cheapest falsifier.** For a proposed scope augmentation, find either an uncovered triangle or a chordless cycle in the actual pair graph. Supply consistent local orders that orient that cycle forward, preserving all stated overlaps. For a tree-shaped claim, exhibit an original clique with event subtrees that do not all meet in a common bag. The positive control uses a chordal graph with its missing triangles covered and derives a common replay.

**Assurance.** The pair and witness bounds are hand deductions for the all-compatible-histories property. They use a standard tree-decomposition characterization for the tree-only comparison. They do not determine the cheapest actual host mechanism, decide runtime availability, or execute an optimizer or proof checker.
