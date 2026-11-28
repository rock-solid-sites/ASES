---
title: Can one private allowance be optimal for every resource bundle?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Safe-randomized-admission-with-private-headroom.md
  - docs/research/kernel-0/Privacy-and-shared-capacity.md
  - docs/research/kernel-0/When-reservations-need-specific-resource-backing.md
last_updated: 2026-11-28
---

# Can one private allowance be optimal for every resource bundle?

A single safe private release simultaneously achieves the best possible success probabilities for all scalar thresholds. With several rows, there is still a sharp success bound for any individual resource bundle. A release optimal for one bundle can conflict with the releases optimal for others. This already happens for two small rows with ordinary neighboring usage changes. [Scalar sharp bound](Safe-randomized-admission-with-private-headroom.md)

## Exact bound for one declared bundle on a graph of hidden settings

Let vertices of a finite undirected graph be the hidden settings admitted by the model. Edges are precisely the pairs between which the release must supply (ε,δ) differential privacy. The graph need not contain every combination of headroom rows. At each vertex h a protected allocator can issue one of some declared safe allowances, including zero. Fix a **nonzero** bundle s among the output menu. Assume that whenever some safe allowance covers s, s itself is a safe output. For coordinatewise budgets this follows by taking fewer units. Under a structured backing contract it needs a separate proof.

Let B contain the vertices at which s is infeasible, and let d(h,B) be the shortest edge distance to B. Let p[d] be the scalar recurrence from the preceding investigation, with p[0]=0 and p[∞]=1. For any safe private allowance mechanism, the success probability of covering s at h is at most p[d(h,B)]. The event is impossible at B. Applying both relevant privacy inequalities along a shortest path gives this bound. If h lies in a component with no infeasible vertex, the bound is one.

The bound is attained for that bundle by reporting s with probability p[d(h,B)] and zero otherwise. Adjacent vertices in a component meeting B have distances differing by at most one. The two defining inequalities of the recurrence then give privacy for the two outputs in both directions. Monotonicity supplies the remaining directions. In components that cannot reach B, always reporting s is safe and has no adjacent infeasible vertex. This proves optimality for this fixed bundle and does not permit selecting the bundle using a hidden setting outside the mechanism.

## An incompatibility at two neighboring settings

Use possible headroom vectors in {0,1,2}², neighboring by one unit in one row. Set ε=0 and δ=1/2. Every single-bundle bound described below is attainable on the whole graph by its own binary mechanism.

At setting (2,2), a simultaneous optimizer would make each coordinate at least one with probability one. It would make each coordinate equal to two with probability 1/2, and both equal to two with probability 1/2. These equalities force the allowance to be (1,1) or (2,2), each with probability 1/2.

At neighboring setting (1,2), attaining the bound for bundle (1,0) requires a positive first coordinate with probability 1/2. For bundle (1,2), attaining the bound also requires probability 1/2. Therefore output (1,1) has zero mass there. Output (2,2) is infeasible there by safety. The event {(1,1),(2,2)} now has probability one in one setting and zero in its neighbor. This exceeds the allowed additive slack of 1/2. Simultaneous optimum for the complete menu is impossible even though every bound needed in the contradiction is individually attainable.

## Verifying a claimed compromise

For a finite explicit settings graph and output menu, use probability variables μₕ(q) constrained to be nonnegative, sum to one, and vanish at unsafe outputs. For each oriented adjacency h→k add nonnegative slacks z(h,k,q) satisfying

```
mu[h,q] - exp(epsilon)*mu[k,q] <= z[h,k,q]  for each q
sum over q of z[h,k,q] <= delta.
```

This is exact for all privacy events. Given a private mechanism, choose each slack to be the positive part of its difference. Summing those positive parts is precisely the largest possible event difference. Conversely any feasible slacks bound every event. Scenario weights, priorities and target success rates for named bundles can be imposed without assuming a universal best solution. Solving the finite formulation would require a separately declared objective and evidence of feasibility/backing, and the explicit menu can be large. This argument does not privilege one selection or measure runtime.

**Disposition.** A resource controller can publish one scalar-backed allowance with the sharp per-threshold property under the previous model. A release over several rows needs a specified utility contract or privacy budget. Declaring which hidden settings are adjacent matters as much as the number of rows. Atomic simultaneous eligibility of the selected bundle remains an independent enforcement obligation.

## Mechanized obligations

The [Lean proof](proofs/PrivateAllowanceVector.lean) checks the additive upper bound along a graph walk and the incompatible mass equations in the two-neighbor example, with probabilities in units of 1/2 for that example. Run `lean docs/research/kernel-0/proofs/PrivateAllowanceVector.lean` on Lean 4.19.0. The recurrence for general ε and the finite optimization equivalence are deductive arguments.
