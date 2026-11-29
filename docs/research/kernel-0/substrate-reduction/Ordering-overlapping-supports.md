---
title: When do overlapping local orders guarantee one coherent history?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Timing-obligations.md
  - docs/research/kernel-0/substrate-reduction/Event-driven-boundary.md
last_updated: 2026-11-29
---

# When do overlapping local orders guarantee one coherent history?

Pairwise agreement on overlapping local orders guarantees a common replay for every set of local orders exactly when two structural conditions hold. The graph of co-observed event pairs must be chordal, and every triangle of that graph must be observed in one local scope. The conditions allow overlap without a global ordering mechanism. They also explain exactly how pairwise agreement can be insufficient when supports create an uncovered cycle.

## Target and earlier results

The September [generalization P3](https://github.com/rock-solid-sites/ASES/blob/00086d1722a22b481daa834b1e2b0f1a2d3e2b9e/docs/research/kernel-0/Kernel-0-Generalization.md#p3-a-parametric-ordering-formulation) gives the complete dependency-graph criterion for a prescribed finite history. The [timing result](Timing-obligations.md#ordering-from-prescribed-local-histories) gives a product replay test with explicit event support. Pairwise orders and chosen starts are enough to check some histories. The new question is whether a fixed structure rules out a cycle for **every** family of compatible local orders, without checking for a global cycle at runtime.

Use a finite set of occurrences and a family of local scopes, each a set of those occurrences with a strict total order. A composite event has the same occurrence identity at every scope. Every pair of scopes agrees on the order of their common occurrences. The question is whether there exists a common order extending all scopes. Preserve any separate required precedence by adding its edges to the actual criterion. Edges outside the scope family need their own proof, or may be included as two-event ordering scopes if they are represented and agree wherever they overlap. This scope property alone cannot supply absent predecessor observations or the actual identity of a shared event.

## Exact structural criterion

Form an undirected graph with one vertex per occurrence. Two vertices are adjacent when they belong to some common local scope. Each scope induces a clique. Two local scopes that share an edge orient it the same way, so each edge has a unique direction and every scope's orientation is transitive.

**Sufficiency.** Suppose a directed cycle exists and take one of smallest length. A shortest cycle has distinct vertices, because an intermediate repetition would give a shorter cycle. It has no chord. Either direction along a chord, together with the part of the cycle returning along the opposite path, produces a shorter directed cycle. If the graph is chordal, a chordless cycle has length three. If every triangle lies in one local scope, its edges instead follow that scope's strict total order. A directed triangle there is impossible. The oriented graph is acyclic and therefore admits a common topological order. Replaying the declared local predecessors under the full support assumptions gives the same transitions and observations.

**Necessity for arbitrary locally ordered histories.** If a triangle has no scope containing all three vertices, orient it cyclically. Every scope contains at most two of its vertices. Put those vertices first in that scope, respecting the one imposed pair direction if there is one, and order all other vertices using one arbitrary common list. The scope orders agree on every common pair, yet their union contains the directed triangle. If the graph instead has an induced cycle of length at least four, orient its cycle edges cyclically. Each scope is a clique, so contains at most two adjacent vertices of this chordless cycle. The same construction orders the scopes consistently, while their union contains the longer directed cycle. The counterexamples concern all possible local orders on the support family. Additional restrictions on allowable semantic or causal histories may rule one of them out.

This rules out exactly which **structural** bad patterns need a proof or prevention. Checking only triangles is unsafe if the underlying graph may have a chordless longer cycle. Checking chordality alone misses a three-event cycle assembled from three pairwise scopes. The result is independent of a chosen clock.

## What the criterion removes and what it still requires

A family arranged as a tree of scopes with the running intersection property is sufficient by merging leaf orders. At a leaf, every event shared with the remainder is also in its neighbor. The two orders have the same common subsequence, so their private intervals can be interleaved around it. Iterating gives a common order. The exact criterion applies to more families. For example, use four events and all four possible three-element scopes. Their co-observation graph is complete and every triangle is covered. There is no scope tree with the running intersection property. Removing any node of such a tree would have to leave the other three connected, since it is the unique scope omitting one event. That would make all four nodes leaves, which is impossible.

The structural property also lifts from fixed event **types** to arbitrary finite repetitions. Assume every occurrence of a type belongs to the same declared scopes, and each type belongs to at least one scope. Two occurrences of that type are adjacent and have the same neighbors outside the pair. If both were on a chordless cycle of length at least four, they would have to be consecutive, and their common adjacency to the next cycle vertex would give a chord. Thus every such induced occurrence cycle would use distinct types and project to an induced type cycle. A triangle using several occurrences of one type is covered by the scope witnessing its type pair, or by any scope of that type if all three agree. Triangles of distinct types use the assumed type coverage. The type structure can prove the property once for every finite run. Any extra occurrence-specific requirement, such as an added real-time edge between formerly disjoint types, needs the actual expanded graph or a separate acyclicity argument.

A substrate can exploit the theorem without computing a total order, or even storing a global record of the history, if its local mechanism already establishes the required agreement. A shared occurrence must have one attributable capture and effect. A pair of effects co-observed at two places must have compatible observed order at both. The condition can remove a *global* cycle check or sequencer. It does not make those local constraints true, supply physical progress, or make a distributed whole effect atomic. Acyclicity gives a serial replay for each finite history under the stated support condition.

[LocalOrder.lean](proofs/LocalOrder.lean) checks the chord-shortening and covered-triangle arguments, triangle and square controls, and finite coverage of the four-triples example. The graph characterization and repetition lift use the constructive arguments above. No scheduler or connected physical substrate was implemented.
