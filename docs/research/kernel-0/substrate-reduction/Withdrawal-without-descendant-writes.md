---
title: When can withdrawal avoid rewriting descendant state?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Specializing-the-transition-law.md
  - docs/research/kernel-0/substrate-reduction/Retained-information-in-the-bounded-model.md
  - docs/research/kernel-0/Grounding-delegated-authority.md
last_updated: 2026-11-29
---

# When can withdrawal avoid rewriting descendant state?

A parent withdrawal can take effect at a dependent gate without changing the child's stored rights. Replacing eager attenuation with a live intersection is exact if the parent cannot restore any right that same child previously lost, measured within the lifetime of the bound dependency. The finite non-reusing Kernel-0 lanes satisfy this condition. Allowing parent restoration without changing the child can force retained historical information back into the substrate.

## What was already resolved

The direct RTL explicitly rewrites a3's mask on restriction of a linked parent and clears a3 on replacement of that parent. The September [generalization P5](https://github.com/rock-solid-sites/ASES/blob/00086d1722a22b481daa834b1e2b0f1a2d3e2b9e/docs/research/kernel-0/Kernel-0-Generalization.md#p5-delegation-depth-is-an-unproved-consumer-extension) shows why updating only an immediate child fails on a longer delegation chain and proposes path intersections. November [grounding research](../Grounding-delegated-authority.md#structural-elimination-and-what-it-costs) establishes the value of binding specific acyclic incarnations. This result compares a fixed-path construction exactly to the **eager irreversible attenuation** semantics, including when the two diverge. No recursive or multiple-parent authority policy is assumed.

## Exact criterion for eliminating eager maintenance

Consider one child incarnation between its own grants or explicit restrictions. Let C be its local base mask at the start of that interval. At the start C is already a subset of the effective parent mask. At subsequent local cuts the bound parent supplies masks P₀,…,Pₙ. The reference automatically intersects the child's current mask with the updated parent at each cut. Thus after cut n it has

```text
eager(n) = C ∩ P₀ ∩ P₁ ∩ … ∩ Pₙ
lazy(n)  = C ∩ Pₙ
```

The two agree at cut n exactly when every right in C∩Pₙ also belongs to all earlier Pᵢ. The reverse containment always holds. This is the exact condition for the retained local mask and current parent gate to suffice at the given cut. To replace the reference at every cut, require the condition at every cut before the next explicitly authorized child transition. If only some bits can ever be probed or consumed, restrict it to those bits and prove the erased distinctions cannot become relevant later.

An independently authorized child restriction to Q⊆eager(n) can start a new interval with local base Q. Since Q⊆Pₙ, the new gate result is already Q. Parent masks that are nonincreasing are sufficient. Monotonicity of the parent's entire mask is stronger than necessary. Growth on a right absent from C cannot change the comparison. Growth restoring a previously attenuated right in C is a decisive counterexample.

## Structural realization under fixed binding

In the bounded model never reissue a lane. After its first grant a lane's rights only decrease, and replacement sets its former mask to zero and grants a distinct unused lane. For a child delegated from a0, keep the child gates attached to the a0 authority observation. In a fixed per-right path the child effect is enabled only when both the child's locally retained bit and the bound parent's live bit are enabled. The same construction can be expressible as series gates along any fixed finite acyclic path with monotone rights on each original incarnation. The effective mask is the intersection of the local constraints on the path and the same proof applies to the path predicate. This eliminates descendant writes, a work list and any requirement to enumerate descendants during parent attenuation. Path signals and their evaluation still exist, and may increase delay or fan-out.

If the effective mask becomes zero, the eager reference's whole read reports zero rights and no current parent link. The physical relation can remain present and be absent from the authoritative projection. It cannot become effective again under monotonicity. This trades explicit clearing for fixed retained structure. With no child-specific restrictions and an exact inherited mask, a child may need only membership and binding. If the child can attenuate independently, its current parent state does not encode which local rights were withdrawn.

The fixed anchor is essential. Substituting the currently selected left lane for the original bound lane lets a replacement with the same rights silently reactivate the old child. The bounded information reduction can derive a **live** parent's identity from the unique current left lane only in a representation that has already shown the child is still linked to that live lane. A lazy gate that leaves a detached binding in place must retain the old anchor in its structure or otherwise prove it cannot retarget. Clearing or preserving an unused parent label in inert storage is an implementation choice once the observer contract is accounted for.

The effect boundary must consume live gate state. A previously accepted signal that can wait beyond revocation, or a path that observes parent signals before the relevant completion window, can evade the gate. The causal publication and observation result supplies the needed obligation, including coherent multibit masks and observer paths. A schematic connection alone gives no timing, isolation or force-of-withdrawal measurement.

## Restorable parents can force retention

Let a child start with all n independent rights and undergo no explicit child change. Allow its parent to be restricted once to an arbitrary mask S and then restored to its original full mask. After restoration every one of the 2ⁿ histories has the same current parent mask and the same child base. The eager **irreversible** result is S. A future authorized attempt probing each right distinguishes those masks. Thus n bits of distinguishable information must survive somewhere under this contract. An eager child mask, a per-incarnation nonincreasing parent clamp, or permanent physical interruption of the affected rights paths can supply it. Each moves or represents the information. A policy that grants the right again as a new effect changes the observer's expected outcome and falls outside the lower bound.

[StructuralWithdrawal.lean](proofs/StructuralWithdrawal.lean) proves the exact per-bit condition, monotone one-step and path reductions, and the restoring-parent obstruction. The report's construction is relative to fixed authentic identities and effective gating. No implementation changed, and the argument does not select a general delegation model or resolve physical overlap.
