---
title: Can early resource bindings leave room for every promised future?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/When-reservations-need-specific-resource-backing.md
  - docs/research/kernel-0/Recovery-as-repeated-decisions.md
last_updated: 2026-11-28
---

# Can early resource bindings leave room for every promised future?

An allocator can know that each admissible future workload has enough resources and still be unable to make an irrevocable choice now. The missing premise is the ability to assign the same early reservations before learning which future applies. This is a separate adequacy question from whether all already-known reservations can be matched or greedily materialized. [Late materialization](When-reservations-need-specific-resource-backing.md)

## A two-future commitment contract

Use indivisible slots with fixed eligibility and simultaneous use throughout the horizon. An early set H must receive physical slots before a future workload is revealed. One of an explicitly listed family of future batches Fᵢ then arrives and must be served using the remaining slots. Different batches are alternatives, and the allocator may choose different future assignments after learning which arrived. Early materialization is irrevocable. Any previously assigned slots outside this comparison are removed from the universe V.

A correct common early binding exists exactly when there is a set U⊆V of size |H| which can be assigned injectively to H and, for each i, Fᵢ has a complete matching in V minus U. For sufficiency, commit any early matching onto that U and use the appropriate residual matching when the future arrives. For necessity, every early choice leaves exactly one U, and all later completions must work outside it. Only the occupied slot set matters to the futures in this model. If a later request depends on who holds a slot, the matching itself, and not just its range, may matter.

Example: four slots have labels (X,Y,Z) as follows.

| Slot | Early class X | Future class Y | Future class Z |
| --- | --- | --- | --- |
| 1 | 0 | 0 | 0 |
| 2 | 0 | 1 | 1 |
| 3 | 1 | 0 | 1 |
| 4 | 1 | 1 | 0 |

Serve one early request of each X class. Scenario Y later requires one request of each Y class. Scenario Z requires one of each Z class instead. Choosing slots 1 and 4 leaves both Y classes for their future, while 1 and 3 leaves both Z classes. Any early pair with different X classes shares Y or shares Z, so it uses up a class that a permitted future needs. Both futures are feasible when planned separately, and no irrevocable binding guarantees both. Randomizing the early choice cannot give a zero-error guarantee against the same alternative futures. The [Lean fixture](proofs/BranchingReservations.lean) checks both positive plans and absence of a common one.

## Where exact planning becomes hard

For each future Fᵢ, the subsets of V matchable into its requests form a transversal matroid. If the full universe cannot already serve Fᵢ, the instance is infeasible. Otherwise this matroid has rank |Fᵢ|. A set U leaves enough capacity for that future precisely when its complement contains a base, which is equivalent to U being independent in the dual matroid. The early matching constraint is independence of U in the analogous transversal matroid for H, with required size |H|. Those reductions make one early and one future constraint a two-matroid intersection. With two future alternatives and freely interchangeable early slots, the early condition is just a size bound and an exact two-matroid algorithm still applies. Matching supplies the independence checks. This classification uses standard matroid intersection, without requiring a new allocator. [Schrijver, *Matroid intersection*](https://page.math.tu-berlin.de/~felsner/Lehre/SemMatS/Literatur/Schrijver-41:MatIntersection.pdf)

With restricted early slots and two futures the exact decision is NP-complete. Reduce perfect three-dimensional matching. Given equally sized classes X,Y,Z and allowed triples, make a physical slot for each triple. Require one early request per x, with access to exactly the slots that contain x. For each y with mᵧ slots, future Y requires max(0,mᵧ−1) requests that can use exactly those slots. Consequently Y remains feasible exactly when the early binding uses at most one slot from each y-class. Define future Z in the same way. A common binding therefore chooses one triple per x and at most one per y and z. Equal class sizes make it a perfect matching. Conversely, a perfect matching leaves enough slots for both possible futures. The construction uses unit reservations with an explicit polynomial-size menu. Complete matches for early and both future batches give a polynomially checkable witness. If desired, restrict inputs to ones where each future is independently feasible with the early requests: separately check those two matchings during the reduction, substituting the fixed four-slot negative example above for immediate failures. [Karp, *Reducibility Among Combinatorial Problems*](https://www.cs.umd.edu/~gasarch/BLOGPAPERS/Karp.pdf)

## Architectural consequence

Delaying the binding until the workload is known can make the four-slot example feasible. An early effect already under way may make delay impossible. Other candidates are to allow safe rebinding under a separately proved stop and custody boundary, change the guarantee to explicitly admit one branch, or reserve enough extra slots for a common binding. A schedule by scenario calculated after the fact is evidence of flexibility, not a witness for an irrevocable decision. A robust admission decision should bind its set of promised scenarios and preserve the actual early choices through recovery. The guarantee does not apply to unlisted futures or additional correlations without a new proof. [Repeated recovery decisions](Recovery-as-repeated-decisions.md)

**Disposition.** The result gives a conditional exact test, a hardness boundary and a minimal-sized explicit control for planning with two futures. It does not estimate a deployed solver's running time or require dynamic allocation in Kernel-0. The code checks only the four-slot witness on Lean 4.19.0. Testing an allocator would require a real agreed scenario contract and separate admission.
