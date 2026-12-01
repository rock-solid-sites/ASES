---
title: Finding a common cut through renewals
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/When-owner-evidence-proves-a-common-cut.md
  - docs/research/kernel-0/Checking-coherent-cuts-across-independent-positions.md
  - docs/research/kernel-0/Finding-a-common-lease-window.md
last_updated: 2026-12-01
---

# Finding a common cut through renewals

An owner can lose eligibility and later regain it. Treating the first start and last end as one continuous interval can create a false common cut. With known local event chains and separable eligibility, both the possibility of joint eligibility and its inevitability in every compatible order have finite graph checks. The checks give different answers and neither identifies evidence actually observed at a particular decision. [Common cuts for single lifetimes](When-owner-evidence-proves-a-common-cut.md) · [Coherent Work Unit cut orders](Checking-coherent-cuts-across-independent-positions.md)

## Finite local chains and a common partial order

Fix a finite accepted partial order of actual events. All its linear extensions are considered possible histories in this profile. Each owner has a known local event chain. A cut between adjacent events in a history corresponds to the ideal of events already processed. An owner's eligibility is a known function of its local prefix length. It can alternate any finite number of times. The required predicate is that every relevant owner is eligible at the same cut. Changes affecting that predicate are represented by their actual events. If an event advances several chains atomically, use the same event vertex on each. Include cuts before the first and after the last event. Restricting which linear extensions can occur by additional joint policy may change the result.

## Find a possible common cut by raising required prefixes

Start with each owner's smallest eligible local prefix length. If any owner has none, no cut can satisfy the conjunction. Include all events required by those prefixes and close the included set under predecessors in the event order. If some owner's resulting phase is ineligible, raise its required prefix length to the smallest eligible one at least as large, then close under predecessors again. Report failure if an owner has no such phase. Each actual increase adds a required event. Consequently the procedure terminates.

Every satisfying ideal must include all the initial requirements. It must include their causal predecessors, and when its local prefix is forced beyond an ineligible phase it must reach at least the next eligible phase. Induction keeps the included set inside every satisfying ideal. Therefore failure is conclusive and any fixed point is itself a satisfying ideal. In the latter case process the ideal first and the remaining events second in a linear extension, giving a possible actual cut. The procedure never enumerates all combinations of renewed lifetimes. Extra events and owners with no eligibility constraint may participate in predecessor closure.

## Test whether a history can avoid every common cut

For each owner, group its ineligible local phases into maximal contiguous windows. A window A starts at event b(A), where eligibility becomes false, and ends at event e(A), the first event after its last ineligible phase. It includes cuts after the start and before the end. Use a shared first marker for a window present initially and a shared last marker beyond the query interval if the window is present at the final cut. These markers add no eligibility changes. Both endpoints and their order are known for each window.

Two windows can cover their union without an intervening uncovered cut in one compatible history exactly when neither is forced to end strictly before the other's start. They may overlap, or one may end at the same atomic event where the other begins. If neither forced separation holds, require `b(A) ≤ e(B)` and `b(B) ≤ e(A)` in the event order. For each pair of distinct endpoints the condition adds a strict edge. Equal endpoints already satisfy it. No single new edge makes a cycle because no opposite path exists. A cycle using both would require old paths from each end to the same window's own start, impossible since every start precedes its own end. The augmented order has a linear extension satisfying both inequalities. For the converse, either forced gap precludes their joined coverage in every order.

Construct an undirected graph of windows with an edge when their coverage can join without a gap. Mark those containing the initial cut and those containing the final cut. There is a compatible history with **no** common eligibility cut exactly when this graph has a path from an initial window to a final window.

For necessity, such a history has at least one owner ineligible at every cut. Whenever a chosen window ends at an event, another window covers the next cut. That window either started at the same event or was already present in the previous cut. Each such step joins coverage. Iterating gives a path from an initial window to a final one.

For sufficiency, take a shortest path `A₀,…,Aₖ` between the marked sets. If the same window contains both endpoints, the claim already follows. Otherwise every adjacent pair on this path permits joined coverage and no nonadjacent pair does. Write `A ≺ B` when the old event order forces `e(A)` strictly before `b(B)`. This relation is transitive. On the path, all nonadjacent pairs are related by it. For every i and j with j≥i+2, their direction is `Aᵢ ≺ Aⱼ`. This first holds for i=0 because the initial window starts at the first marker. If `Aᵢ ≺ Aᵢ₊₃`, its successor `Aᵢ₊₁` must precede `Aᵢ₊₃` among the nonadjacent pair. The reverse would imply `Aᵢ ≺ Aᵢ₊₁`, contradicting their adjacency. For later j, switching the direction at the next vertex would similarly force a comparable adjacent pair. Induction gives all forward directions.

Add the strict edges for joined coverage along the whole path. A cycle would have to use new edges, with intervening old paths from some end e(Aₜ) to the start b(Aᵤ) of another interval. A nonempty old path forces u≥t+2 by the direction just proved. An added edge starts at b(Aₛ) and ends at e(Aₜ) for |s−t|=1, so the next start's index increases.

An empty old path means e(Aₜ)=b(Aᵤ). This forces u to be a neighbor of t because nonadjacent pairs have a forced strict separation. It also forces u≠s, since a new edge has distinct endpoints. The only way to decrease the index is s=t+1 and u=t−1. But `Aᵤ ≺ Aₛ` then forces `e(Aₜ)=b(Aᵤ) < e(Aᵤ) < b(Aₛ)`, contradicting adjacency of s and t. Thus the index also increases across empty old paths. No cycle is possible. In a linear extension of the augmented graph the successive windows join, giving coverage of every cut between the initial and final ones. Every covered cut has an ineligible owner.

## Scope of the decision

The closure check identifies a possible witness cut. The window graph decides whether every compatible history has at least one witness cut, and can produce a counterhistory when one is avoidable. Its edges can be obtained from reachability in the partial order, followed by a graph search. This sufficiency relies on a shortest path and the endpoint order. Independently asserting pairwise overlaps or boundary connections along an arbitrary sequence supplies no common history certificate.

A result that some all-eligible cut is inevitable still does not tell a protected collector where it is acting. For an actual acceptance event the guard needs observations binding eligibility to that event. If exact tenure identity matters, the local eligible phases must encode the permitted incarnations rather than a Boolean union over unrelated ones. [Evidence at an actual acceptance cut](When-owner-evidence-proves-a-common-cut.md)

**Basis and cheapest falsifier.** These are hand deductions under complete local chains, exact event precedence and admissibility of all linear extensions. A small negative control for the interval-hull shortcut uses one owner eligible on two disjoint windows and another eligible only in the gap, with those orders forced. For the inevitability criterion, a shortest path is useful only if the corresponding augmentation is acyclic and the resulting execution covers every actual cut. A same-event handoff from one ineligible owner to another is a positive control for joined coverage. Treating that event as two separate changes introduces an order and a possible cut absent from the model. Hidden authority transitions or coupled guards can violate its assumptions. No real lease, runtime check or proof execution was run.
