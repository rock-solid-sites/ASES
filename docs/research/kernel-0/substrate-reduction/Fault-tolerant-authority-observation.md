---
title: How many observations must remain trustworthy at the effect?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/How-independent-are-authority-checks.md
  - docs/research/kernel-0/Minimum-revalidation-at-commit.md
  - docs/research/kernel-0/substrate-reduction/Timing-obligations.md
last_updated: 2026-11-29
---

# How many observations must remain trustworthy at the effect?

One correct observer can be enough to prevent an unauthorized effect even when the holder cannot identify it. Requiring useful success under the same observation faults can need more. For independent copies of one Boolean fact, tolerating f arbitrary erroneous reports with safety under fault and success when healthy takes exactly f+1 reports. Demanding success even under f faults takes 2f+1 in the same model.

## Scope and evidence

The earlier [fault-support analysis](../How-independent-are-authority-checks.md) determines which paths and checks are subverted together. [Minimum revalidation](../Minimum-revalidation-at-commit.md) asks which coherent facts separate distinct decisions after allowed interference. This argument combines the two for a prescribed effect with potentially faulty observations. It asks when an existing source can be omitted or allowed to misreport without changing the guarantees. It does not assume that adding replicas is a reduction.

Fix a concrete coherent effect situation, including the actual current authority, bound offer and attempted effect. A healthy channel reports its designated value at that cut. A fault support F allows arbitrary substitution of the report on each channel in F. The allowed family can come from separate physical fault domains, or multiple channels can be corrupted by a single domain. The calculations are exact when all substitutions inside a declared F are possible, and sufficient for protection when this is a conservative overapproximation. Assume the accepting effect gate itself is correctly enforced, controls all consequence paths, and uses only the named observations for this decision.

## Exact observation criterion

For two effect situations s and t, let Δ(s,t) be the set of channels whose healthy values differ. Compare a fault support F allowed for s and G allowed for t. There is an observation possible in both situations precisely when

```text
Δ(s,t) ⊆ F ∪ G.
```

If a differing channel stays healthy on both sides, its two fixed answers cannot match. Otherwise choose a report agreeing with every healthy channel on both sides. On channels with no prescribed value either original value suffices. The proof allows distinct physical fault classes for positive and forbidden situations.

A deterministic gate cannot allow a required effect and exclude a forbidden effect on the same observed report. Conversely, if the two observation families are disjoint, allow exactly the observations required for success. Every other report can abstain or deny where the service contract permits. To support exact labelled outcomes, apply the disjointness condition between different required labels. This is an information criterion. Its decoder may require arbitrary computation unless the separation has a simple structural witness.

The same criterion checks removal of a channel. Project away that channel and recompute the differing sets and the actual fault supports. If an opposed pair can now be made observationally identical, no clever validator repairs the omission under the same input and success obligations. If separation remains, the report need not be trusted for the declared effect. Treating an observation as freely corruptible is also expressible by including it in all considered fault supports.

## Sharp Boolean instance

Suppose n channels each observe the same current Boolean authority fact, at most f may masquerade arbitrarily and there are no shared faults beyond those represented as allowed supports. To preserve fault-free success, consider the all-true report when authority holds. If n≤f, a forbidden situation can forge that exact report. If n>f, requiring all reports to be true is sufficient for safety and meets the healthy positive requirement. Therefore f+1 is the sharp minimum under that selected success obligation.

If success is mandatory even under f faults, positive reports may have as few as n−f true entries. A forbidden situation can have up to f true entries. Their observation sets intersect when n≤2f, because the entire set of n differing coordinates can then be covered by two allowed supports of size f. Otherwise a threshold of f+1 true reports separates them. This proves 2f+1 optimal for every deterministic decoder in this model, including ones that use channel identity instead of a count.

The distinction can remove a redundant source if liveness under false negatives was never required and healthy positive histories still exist. For f=1, two independent reports in series suffice for safety and healthy-service success. A single false negative can stop service. If one failure must leave every legitimate request available, a third independent report is necessary for this Boolean observation class. When faults are detectable omissions only, one authentic affirmative report cannot turn a forbidden fact into true. Tolerating f omissions while still offering success then needs f+1 sources. That less demanding trust argument depends on the actual omission-only premise.

Neither count proves observer independence. A common authority register that can be rolled back may make all nominally separate readers return the same wrong answer. A single corrupted route that can affect the sink without consulting any report defeats the model. Also, honest historical reports can collectively support an unauthorized *current* effect if the gate uses them after invalidation. The earlier timing and effect-cut obligations still apply.

[FaultyObservation.lean](proofs/FaultyObservation.lean) proves the exact overlap judgment for arbitrary typed channel values, the equivalence to separability, and both threshold inequalities. No redundancy, physical fault independence, attack behavior or implementation has been measured here. The result identifies the observation and availability premises that would have to be demonstrated for a candidate.
