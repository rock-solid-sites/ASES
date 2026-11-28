---
title: How much success can safe randomized admission promise privately?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Privacy-and-shared-capacity.md
  - docs/research/kernel-0/Disconnected-resource-allowances.md
last_updated: 2026-11-28
---

# How much success can safe randomized admission promise privately?

A backed allowance can be randomized to hide some of another Work Unit's use while never approving more than the available headroom. The cost is a sharp limit on the probability of completing an otherwise feasible request. For a single scalar release, one distribution attains the best possible probability at every threshold simultaneously. The model concerns an explicit statistical guarantee for one publication cut. [Deterministic disclosure result](Privacy-and-shared-capacity.md) · [One-sided private padding, Case, Honaker and Movahedi](https://arxiv.org/html/2110.08177v1)

## Exact pointwise limit

At a fixed cut the hidden integer headroom is r in {0,…,C}. A mechanism reports an integer backed allowance Q with 0≤Q≤r on every outcome. Adjacent settings differ by one unit of r. Use the usual two-way (ε,δ) differential privacy inequalities for **every** event in the reported allowance. Write a=exp(ε)≥1. For any requested threshold s≥1, let xᵣ be the probability of Q≥s at r. Safety fixes xᵣ=0 for r<s. Let d=r−s+1 at feasible r.

Apply the privacy inequality to success going from r−1 to r. Also apply it to failure going from r to r−1. These two inequalities give xᵣ≤F(xᵣ₋₁), where

```
F(x) = min(1, a*x + delta, 1 - (1 - x - delta)/a).
p[0] = 0
p[d+1] = F(p[d]).
```

Since F is nondecreasing, xᵣ≤p[d] by induction. Pure privacy with δ=0 forces p[d]=0 at every finite distance. Under ε=0, the bound is min(1,dδ). For a=2 and δ=0.1, the first five probabilities are 0.1, 0.3, 0.7, 0.9 and 1. In particular the probability of approving exactly at the capacity boundary is at most δ, however large ε is. This uses exact safety in the neighboring world and holds for a single binary admission query as well as a full allowance release.

## A single backed allowance attains all the bounds

For δ>0, p[d] reaches 1 in finitely many steps. Before saturation, the increase is at least δ/a unless the step already reaches 1. Let D be the first saturated index and let w[d]=p[d]−p[d−1] for d≥1, with zero weights after D. Draw nonnegative noise Z with probability w[d] of Z=d−1, and publish Q=max(0,r−Z). This is a one-sided padding mechanism reflected to protect an upper allowance. It never overgrants, and for s≥1 at feasible r it has Pr(Q≥s)=Pr(Z≤r−s)=p[d]. For δ=0 publish zero. [Canonical noise and trade-off recurrences, Awan and Ramasethu](https://jmlr.org/papers/v25/23-1624.html)

Bounding only threshold events would not in general prove full privacy. Here the following check covers **all events**. For finite distributions μ and ν the largest value of μ(E)−aν(E) is the sum of positive per-output differences; include precisely the outputs where that term is positive. Compare μ at r with ν at r−1 for r≥1.

- At q=r only μ has mass, w[1]=δ. At 1≤q≤r−1 the respective masses are w[d+1] and w[d] for d=r−q. The slopes of the three pieces of F lie between zero and a, so w[d+1]≤a w[d]. At q=0 the mass is no larger at r than at r−1. Hence the forward sum is δ.
- In the reverse direction, if r<D, both arguments defining w[d+1] lie in the part of F below saturation. There its slopes are at least 1/a. Thus no positive difference arises at q>0. At q=0 the difference is 1−p[r−1]−a(1−p[r]), at most δ by the recurrence.
- If r≥D and D≥2, only the last increment and its predecessor can contribute a reverse excess. The final mass w[D]=1−p[D−1] is at most δ because the second affine bound must permit saturation. For r=D it occurs at q=0; for r>D it occurs at q=r−D. The other possible term is max(0,w[D−1]−a w[D]). Their sum is at most δ: the recurrence at D−1 gives w[D−1]−(a−1)w[D]≤δ. If D=1, δ=1 and the bound holds directly.

This establishes both inequalities for every event and all adjacent inputs up to the declared capacity. The resulting allowance stochastically dominates every safe private scalar mechanism under the stated adjacency and one-release contract because each tail meets its individual upper bound.

## Where the Work Unit can use the result

The allowance must be backed throughout the period when its recipient can act on it. Later replies may depend on that fixed backed allowance and the scope's own actions. Under those premises the complete consumer transcript is post-processing of one release. Dependence on hidden usage through new admissions, timers, errors or provider responses would need an additional privacy argument. So would recurring fresh releases or a privacy unit allowed to change several rows at once. A stable public escrow avoids repeated disclosure only insofar as later valid uses are independent of the hidden headroom.

**Disposition.** This is a conditional guarantee and sharp utility limit for a scalar release. It leaves open the policy choice of acceptable false refusal, the adjacency unit and any composed disclosure budget. There is no deployed admission mechanism or tested privacy of an operational trace here.

## Mechanized obligations

The [Lean proof](proofs/SafePrivateAllowance.lean) checks support propagation for the zero-slack inequality and the tight additive tail bound and saturation recurrence at ε=0, using scaled integer probabilities. Run `lean docs/research/kernel-0/proofs/SafePrivateAllowance.lean` on Lean 4.19.0. The general distribution and full-event proof above are deductive, with no claim of floating-point or implementation correspondence.
