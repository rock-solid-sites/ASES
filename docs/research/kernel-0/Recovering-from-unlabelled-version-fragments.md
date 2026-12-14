---
title: Recovering from unlabelled version fragments
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Surviving-content-at-handover.md
  - docs/research/kernel-0/Grounding-modular-assurance-after-recovery.md
  - docs/research/kernel-0/What-survives-loss-of-the-native-witness.md
related_documents:
  - docs/research/kernel-0/substrate-reduction/Recovery-evidence-before-an-in-place-install.md
last_updated: 2026-12-01
---

# Recovering from unlabelled version fragments

Even if every allowed assignment of surviving fragments to versions would suffice with version labels, the unlabelled fragments may still be ambiguous. An exact recovery criterion compares explanations across assignments. Under explicitly bounded staleness, redundancy can also make those labels unnecessary for the required content projection. That does not recover a missing authoritative version choice.

## Decision and profile

The [content survival result](Surviving-content-at-handover.md) checks linear fragment recovery for one named version. [Modular assurance](Grounding-modular-assurance-after-recovery.md) shows why authentic local checkpoints can nevertheless describe different cuts. This report asks when a known current release's required *content* can be recovered from fragments that may belong to it or to one earlier release, without knowing the assignment.

A trusted source has designated which logical version the recovery must serve. The old and current values are binary vectors u and v of dimension n. Each available fragment i is authentic for its named slot, and yields `Aᵢu` or `Aᵢv` for a known binary matrix Aᵢ. The allowed sets M of fragment slots holding current rows are specified by the interruption and custody profile. The observer sees the concatenated rows, without trustworthy version labels. Its required output is `Lv` for a fixed binary matrix L. The two values can be chosen independently for the linear form below. Additional trusted contents or affine constraints change the compared possibilities and should be included.

For an allowed mask m, write `Tₘ(u,v)` for the stacked observation in that assignment. A known mask reduces to a one-version calculation. The difficult case is that m and another allowed mask may map different values to the same rows.

## Exact cross-assignment test

For every pair of allowed masks m and q, including equal masks, require

```text
Tₘ(u,v) = T_q(u′,v′)  ⇒  L v = L v′.
```

**Necessity.** Equal recovered rows are the same trusted input. Any two legitimate explanations which require different outputs refute an exact answer from those rows alone.

**Sufficiency.** For a legitimate row tuple, find any allowed mask and values that explain it. The implication guarantees every alternative gives the same required projection. Returning that projection serves the exact contract. An implementation may reject an observation with no explanation. This is a recovery computation on declared evidence, not a claim about the cost of finding an explanation.

Over GF(2), form the block matrix `[Tₘ T_q]` on `(u,v,u′,v′)`. Its kernel is every pair of explanations with identical rows. The test is exactly that all rows of `[0 L 0 L]` lie in the row space of that block matrix. Inclusion makes the required difference vanish on the kernel. If a row is outside the space, orthogonality supplies a kernel vector with nonzero required difference. That vector is a concrete pair of confused legitimate explanations. Fixing m=q tests only ambiguity *within* one assignment; it can miss the decisive pair.

## Separating cases

- With two scalar copies and exactly one holding the current value, the rows `(0,1)` could mean old zero and current one, or current zero and old one. Every labelled assignment suffices. Recovery without any other trusted distinction fails.
- With n scalar copies and at most f old copies, `n>2f` suffices by majority. The current value has strict majority even if its individual copy locations are unknown. No single location must be known to be current. For `n≤2f`, choose a vector with at most f zeroes and at most f ones. It is compatible with either current bit and an opposite old bit. Thus the majority threshold is tight for that two-version scalar profile.
- A known full-rank subset of current fragments suffices for exact current contents. The majority example shows that such a fixed subset is unnecessary in general. A proof that each possible subset has enough rank still needs cross-assignment separation.

If the owner also forgot **which version** became authoritative, that is a separate observation problem. Two versions can have the same content while carrying different current authority, attributed outcomes or exact replay rights. Neither majority nor a rank certificate can decide a distinction outside the target projection. Equally, complete version selection evidence does not ensure surviving bytes suffice. Both facts must be related to the same acceptance cut when the reference needs both.

**Cheapest falsifier.** Keep the designated current version and all observed fragment bytes fixed, but vary which independently stale owners emitted them. Check whether the required current projection changes. In a linear model a violating pair is one kernel vector as above. The positive test covers cross-mask comparisons as well as per-mask recoverability.

**Assurance.** These are hand deductions for declared authentication, version and fault semantics. They do not establish a source of the current-version choice, actual failure independence or minimum data movement. No storage experiment or proof execution was used.
