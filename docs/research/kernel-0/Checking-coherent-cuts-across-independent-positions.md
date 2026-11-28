---
title: When do independent Work Unit histories admit one coherent cut order?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Repeated-handover-histories.md
  - docs/research/kernel-0/Checking-handover-when-replacement-order-is-unknown.md
  - docs/research/kernel-0/When-separate-checks-prove-one-legal-effect.md
last_updated: 2026-11-28
---

# When do independent Work Unit histories admit one coherent cut order?

Each owner can preserve its exact succession of versions without keeping a total order of every other owner's transitions. A verifier can still check some coherent multi-owner histories in linear time. The key condition is that the allowed phase vectors for each observation form a product of intervals. A disjunctive guard about the joint state can defeat this reduction even though every individual projection is an interval. [Known-order single-position check](Repeated-handover-histories.md) · [Separate guard observations](When-separate-checks-prove-one-legal-effect.md)

## Exact graph procedure for rectangular observations

Fix a finite trace with all relevant event vertices and authenticated precedence edges. Each resource owner has a known local chain of distinct successive versions, numbered from zero. Each replacement event installs a particular new version in its owner chain. There may be no known order between replacements at different owners. An event v observes conditions on the vector of phases in force immediately before its own decision. For each relevant owner a, the observed outcome permits any phase from l(v,a) through u(v,a), inclusive. There are no other joint constraints on its outcome. All changes affecting those observations appear at their designated vertices. This model does not include operation effects whose locally legal order is undetermined within a phase.

Include the known installation chains in the precedence graph. Add the following edges for each nonempty interval.

- When l>0, add installer(a,l) → v.
- When u is below the last supplied phase, add v → installer(a,u+1), unless it is v itself and v is observing its pre-state.

The initial phase needs no installing event. A lower-bound edge from v to itself makes the trace infeasible: it would ask its own pre-state to include a change yet to happen. An empty interval is infeasible immediately. An omitted constraint can allow the whole local phase range.

**The trace is feasible exactly when the resulting graph is acyclic.** Any legal decision order respects both edges: its lower version has been installed, and nothing beyond its upper version has. Conversely topologically sort the graph. For each v the latest installer at each owner is at least the lower version and at most the upper, using the fixed local order. Thus the chosen pre-state vector belongs to the whole box. Processing these events in that order gives one legal explanation for all observations. This is linear in explicit events, precedence edges and supplied interval constraints, apart from reading the effect records themselves. Cycle edges give a short, inspectable explanation in terms of the relevant cuts. The [Lean proof](proofs/ScopedDecisionOrder.lean) checks the interval-to-order equivalence.

## A joint constraint changes the problem

Consider two version chains with one update apiece. An observation can be valid only if exactly one update has been installed. Each per-owner projection is the interval [0,1]. Place the observation after both updates by real-time precedence. The projected graph says it is legal, but the original joint policy rejects the only possible vector (1,1). This counterexample applies with independent storage and authenticated exact edges. It does not require an owner to lie.

There is an exact hardness boundary for a simple joint extension. Allow a replacement's observed result to require, immediately before that replacement, that exactly one of two other owners already installed its update. Make one owner and one replacement per label. A Betweenness condition (a,b,c) becomes the requirement at b that exactly one of a and c has updated. If several triples share middle b, attach all of their conditions conjunctively to that same decision. All replacements overlap and there are no extra order constraints. The decision order satisfies the observations iff it satisfies every original Betweenness triple. Guessing and checking a total order is polynomial. Thus even one update per owner and preconditions made of these small joint observations suffice for NP-completeness. The construction permits a joint observation at a protected change. It makes no claim about an API exposing only separate reads. [Opatrný, *Total Ordering Problem*](https://doi.org/10.1137/0208008) · [Unknown-order comparison](Checking-handover-when-replacement-order-is-unknown.md)

## What to capture

A history recorder for independently evolving positions can keep exact local succession and cuts for only the dependencies a particular outcome actually reads, if its specification proves the interval product assumption. Authentic paired outcomes that couple scopes must instead retain the combination or an equivalent joint relation. Replacing it by a wider box gives a one-sided rejection filter. A cycle still refutes the trace when each projected bound is necessary, but graph acceptance can be spurious. A joint relation enforced elsewhere can make the larger box adequate only if its invariant is proved for every candidate trace reaching the checked boundary.

**Disposition.** The result supplies an efficient verification class and a discriminator for widening it. It applies to a completed abstract history with the stated scope-order facts. It does not certify completeness of native traces, add a global authority, or decide which effects should share a cut. No new runtime investigation was started.
