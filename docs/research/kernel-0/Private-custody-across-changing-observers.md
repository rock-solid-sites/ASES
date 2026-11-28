---
title: Which retained Work Unit views leak when combined?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/When-private-work-can-survive-holder-loss.md
  - docs/research/kernel-0/Surviving-content-at-handover.md
  - docs/research/kernel-0/What-a-receipt-reveals.md
last_updated: 2026-11-28
---

# Which retained Work Unit views leak when combined?

A holder visit in each of two epochs can reveal nothing by itself and still disclose a confidential value when both views survive. Ordinary custody proofs check whether enough of the intended contents survive an admitted loss. A complementary isolation proof must account for all fragments or receipt facts an unauthorized observer can combine through the declared history. [Private custody threshold](When-private-work-can-survive-holder-loss.md) · [Unmasked content recovery](Surviving-content-at-handover.md)

## Exact linear check at a fixed exposure pattern

Let x be a content vector over a finite field, and z a uniform independent mask vector. Fix an exposure pattern, including which old and current views are accessible together. Stack its content-dependent evidence as y=A x+B z. Let Lx be the projection that observer is already entitled to learn. Assume the matrices and labels themselves expose no further distinctions. The pattern is fixed independently of hidden content or its shown outputs. A data-dependent exposure mechanism needs its own transcript analysis.

For fixed x the observable y is uniform on the affine set A x+im B, because each point in the image has equally many preimages under B. Thus two contents x and x' with the same authorized projection are indistinguishable exactly when A(x−x') lies in im B. The view preserves the declared secrecy for all contents exactly when

```
A(ker L) is contained in im B.
```

If it fails, a difference h with Lh=0 and Ah outside im B separates two contents with disjoint possible views. The observed mask need not be known for the separation. Take C with rows forming a basis of the linear functionals that vanish on im B. Then C y=C A x and two possible y values lie in the same coset precisely when they have the same C y. Together with Lx, those values describe exactly what the distribution makes distinguishable in this linear model. Equivalently each row of C A must lie in the row space of L for the secrecy condition. Row reduction or a violating h gives a checkable certificate.

An authorized recovery audience can have a different observation matrix. For its desired output Mx, exact reconstruction from its complete view and Lx is possible iff the rows of [M,0] are in the span of the rows of [A,B] and [L,0] **for that audience**. Inclusion supplies a linear decoder. Failure supplies a joint content-and-mask difference in the kernel of the available observations with different required outputs. This generalizes the unmasked reconstruction check. It is possible to demonstrate confidentiality for one audience and useful reconstruction for another without embedding either policy in a named kernel primitive.

## A retained copy changes the checked pattern

For one secret bit x and one uniform bit z, suppose the first accessible view is z and a later view is x XOR z. Each alone is uniform independently of x. Together they determine x by XOR. Replacing z in the second copy with a fresh independent mask preserves both marginal properties and makes the joint view uniform on all four pairs, regardless of x. The [Lean proof](proofs/CustodyAcrossObservations.lean) checks the unique mask preimages and the reconstruction equation.

More generally, independent sharing coins per epoch give a block-diagonal B for an observer's pooled views. If the required indistinguishability holds for each block relative to the common L, it holds for their stack. Reusing masking relations, exposing refresh intermediates, or preserving readable old snapshots can change the live observation matrix. Counting only the current holders can then miss a failure even if each current placement has a valid static secrecy proof. Including a copied old message merely because it has an old epoch is necessary if it remains readable by that observer.

## Scope of any revocation promise

An authorization decision can close future protected reads. It cannot erase an observation that is already in the recipient's permitted prefix. If the selected guarantee is that a retired execution gains no additional content distinctions, take its existing authorized view as part of the comparison and include reachable late deliveries in the new observer's evidence. An authentic old receipt justifies a historical fact only for the audiences permitted to learn it. Stored ciphertext, access to its key, decryptable earlier snapshots and metadata need to be considered together. Refreshing masks is a sufficient construction only if the actual retention, exposure and recovery protocol justifies the resulting independence. [Herzberg et al., *Proactive Secret Sharing*](https://doi.org/10.1007/3-540-44750-4_27)

**Disposition.** Audit custody and observation as two checks over the same retained artifact and epoch graph. The fixed-pattern model gives exact certificates or shared-view counterexamples. Dynamic or adaptive observers, cryptographic implementation, keys, erased copies and actual failure domains require further correspondence. The bit fixture was proved in Lean 4.19.0. The general linear-algebra results are deductive. No operational trial was used.
