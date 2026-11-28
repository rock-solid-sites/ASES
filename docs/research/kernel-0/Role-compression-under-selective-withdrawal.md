---
title: How much can role scopes compress independently withdrawable authority?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Authority-without-containment.md
  - docs/research/kernel-0/Reparenting-and-surviving-withdrawals.md
  - docs/research/kernel-0/Grounding-delegated-authority.md
last_updated: 2026-11-29
---

# How much can role scopes compress independently withdrawable authority?

A few overlapping roles can encode a large permission set and allow any one target to be withdrawn. The same representation can fail when the owner needs to keep withdrawing further targets without adding or editing grants. This distinction supplies an exact test for using roles as a compact Work Unit authority boundary. [Scope versus containment](Authority-without-containment.md) · [Surviving withdrawal power](Reparenting-and-surviving-withdrawals.md)

## Fixed role scopes and deletion-only membership

Fix one policy subject, one effect kind and a finite set of n target identities. Initially it may exercise the effect at every target. Its authority is the union of the extents of its active role links. Extents themselves are fixed. A withdrawal may remove any subset of the subject's active links and cannot add links or modify scopes. The observation is whether the subject remains authorized at a target. The model says nothing about the actor entitled to remove role links or the protected cut needed to expose a whole change.

For a target t, it is possible to withdraw t while preserving every other target iff each u≠t has some initially active role that covers u and excludes t. Necessity follows from the fact that a role still admitting u must remain linked, and no remaining role may cover t. For sufficiency delete every linked role that includes t and keep the rest. The [Lean proof](proofs/SelectiveRoleWithdrawals.lean) checks the equivalence directly.

For each target t write I(t) for the set of active roles that contain it. To permit any one target to be withdrawn from the **initial** state, all n sets I(t) must be nonempty and pairwise incomparable by inclusion. The condition is exact because the withdrawal test requires I(u) minus I(t) to be nonempty for every ordered distinct pair.

## Tight size for the one-withdrawal promise

For n≥2, the minimum number k of active roles is the least k for which

```
binomial(k, floor(k/2)) >= n.
```

For the upper bound assign the targets distinct sets of the same middle size among the k roles. Define each role's extent by that assignment. No one target's pattern contains another's pattern. The witness uses only ordinary union of the remaining role extents. For the lower bound, extend a uniformly chosen ordering of the k roles into a chain of its prefixes. At most one incomparable pattern appears in that chain. A fixed j-element pattern appears with probability 1/binomial(k,j), by counting permutations with that initial subset. Summing these probabilities gives at most one. Since the binomial coefficients are maximized at the middle size, there can be at most the displayed number of patterns. For example four roles admit six initial targets with any one withdrawal, by choosing all six two-role patterns.

## A bounded sequence of withdrawals

If up to d targets may be withdrawn, the exact condition is that for every removed set D of size at most d and each surviving target u, some role covers u and avoids **all** of D. Any retained role in a correct state must avoid D, and retaining all such roles preserves every possible surviving use. The rule can be executed online: drop each role on its first collision with a newly withdrawn target. The intersection of the role filters is the same as filtering the union of withdrawn targets. No reactivation or choice of withdrawal order is needed. The Lean file checks this general criterion and the filter composition law.

In the incidence representation the condition says that I(u) is never covered by the union of any d other incidence sets. This is a cover-free family, also expressed as a disjunct binary code. It is stronger than pairwise incomparability when d>1. For example the four-role construction above no longer works for every pair of withdrawals. If I(u)={1,2}, withdrawing targets with patterns {1,3} and {2,4} removes both supporting roles. [Kautz and Singleton, *Nonrandom Binary Superimposed Codes*](https://doi.org/10.1109/TIT.1964.1053689)

There is a simple existence bound between the two extremes. For n≥2 and 1≤d<n, let each role include each target independently with probability 1/(d+1). For fixed (u,D) a role witnesses separation with probability at least 1/(e(d+1)). There are at most n^(d+1) pairs (u,D), since each sorted subset of at most d other targets fits in a length-d list padded with a distinct symbol. The chance some condition is missed is below one with ceil(e(d+1)((d+1) ln n + 1)) roles by the union bound. This proves existence using O(d² log n) roles, and the direct singleton construction always uses n. It is a bound on representation, not a deployment proposal to use an unchecked random matrix. A lower bound follows from the number of distinct required remaining target sets: 2^k must be at least the sum of binomial(n,j) over j from zero through d, since each retained link subset has only one observable authority extent.

## Repeated exact withdrawal needs singleton support

If every subset must be reachable as the exact remaining target set, each target requires an initially linked role whose extent is that singleton. Reaching the singleton needs at least one role covering it, and any other target in that role would still be authorized. Conversely singleton roles suffice. Each distinct target needs its own such scope, so n is both necessary and sufficient. A stronger online promise to withdraw any requested target at each step while preserving all remaining targets implies the same requirement: keep one target and withdraw all others one by one. With singleton roles deletion gives the explicit online construction.

The result explains why a compact configuration with one-step positive controls can be an inadequate continuing design. Changing scope definitions, using negative overrides, consuming tokens, or allowing an authenticated replacement of role links changes the representational family. Such mechanisms can justify a different bound but need their own authority and recovery semantics. If several subjects share role types, the criteria apply to each subject's actual links. This result does not count globally shared policy statements or determine the cost of per-subject link state.

**Disposition.** State the complete sequence of allowed withdrawals before crediting compression. A first positive transition can pass even when the continuing contract requires separately withdrawable target supports. The Lean 4.19.0 file checks the structural equivalences and filter composition without additional axioms. The combinatorial size proof is deductive. No new policy or runtime trial was adopted.
