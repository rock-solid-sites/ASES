---
title: Which decisions can ignore an unsettled effect?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Which-pending-gate-stops-native-progress.md
  - docs/research/kernel-0/Removing-order-between-work-unit-effects.md
  - docs/research/kernel-0/Moving-unsettled-delivery-between-effect-owners.md
  - docs/research/kernel-0/When-separate-checks-prove-one-legal-effect.md
last_updated: 2026-12-01
---

# Which decisions can ignore an unsettled effect?

A missing historical settlement can leave some protected decisions fully determined. Which ones remain determined depends on what they read and how later actions propagate uncertainty. A proof limited to fields unread at the current cut can miss a later operation that moves an unsettled difference into an authoritative guard. [Native shared progress gate](Which-pending-gate-stops-native-progress.md)

## Exact observations at one cut

Model a bounded authoritative data view as x∈Fⁿ over a finite field. The scope, relevant authority and operation identities are established separately. Given one set of retained observations, let X be the nonempty set of compatible data views at a cut. Write W for the linear span of all differences x−y for x,y∈X. This span is an algebraic tool. A vector in it need not itself occur as the difference between two reachable histories.

An observer can determine the exact linear projection Lx from the retained evidence exactly when W is contained in the kernel of L. If L kills every possible difference, any representative of X gives the right answer. If L is nonzero on the span, at least one of the generating differences has a nonzero output. Its two histories require distinct answers on identical retained evidence. An exact affine reply has the same condition on its linear part. A Boolean policy such as `allow iff Lx=0` can be uniformly false even when Lx varies. For exact `allow` on the declared request, every compatible instance must be legal. The source still has to protect the effect it actually performs, including its current authority and dependencies. [Exact checks over candidate instances](When-separate-checks-prove-one-legal-effect.md)

With translations uᵢ representing independently settled effects, suppose the effect of any subset can be missing from the retained outcome evidence and all those subsets are possible. Then W is the span of the uᵢ. The same argument works for correlated settlements by taking only the differences of reachable combinations. Counting the uncertainties independently when their histories are correlated can reject an otherwise determined decision.

## Preserve the separation through later work

Suppose the allowed fresh authoritative transformations use known affine maps x↦Bx+b. The data-independent transformations and their permitted compositions are part of this profile. Every considered word is allowed independently of the old unresolved difference. Let the family of exact guard inputs and replies have linear projections L. Offsets are fixed by the attributed fresh requests. Starting from a difference z, a common word maps it to the product of the corresponding linear parts applied to z.

Let N₀ be the intersection of the kernels of the listed projections. Define

`Nₖ₊₁ = Nₖ ∩ ⋂_{B} B⁻¹(Nₖ)`.

Here the preimage is defined for any linear B, including singular B. Induction shows Nₖ contains exactly the differences invisible to every listed projection after every word of length at most k. For the induction, either the word is empty or its first map B sends the difference to the previous subspace test. The decreasing chain becomes constant after at most n strict drops. The limiting subspace N is the largest common invariant subspace inside N₀. Any invariant subspace inside N₀ survives every iteration. Thus W⊆N is the exact condition for ignoring those differences forever for these observations. If the condition fails, some pair of actual compatible views differs in an output after an admissible word with length at most n. A basis combination can only witness failure when one of its generating differences also fails some linear observation.

For example, take a missing increment in the first of two coordinates and a current reader of the second. That reader is independent at the initial cut. A later permitted swap of the coordinates moves the difference to the second coordinate, where the same reader distinguishes it. If every fresh transformation leaves the first coordinate's span invariant and no guard or promised reply reads it, the difference stays invisible. If authority, inputs or state restrict which words can occur, reachability must be checked with those constraints. The common-invariance test with extra words supplies a sufficient condition and its extra paths need not be actual counterexamples.

## Forgetting where a settled effect occurred

There is a distinct check when recovery learns the exact set of old translations that happened, with no retained relative placement among fresh operations. Fix the order of m exact fresh affine effects with linear parts B₁,…,Bₘ, and suppose an old translation uᵢ may occur after any one of a specified set of fresh-prefix lengths k. Its contribution to the final view is `Bₘ … Bₖ₊₁ uᵢ`, taking the empty product at k=m. This follows by passing its increment forward through each later affine transformation. Contributions from all translations add to the known fresh-only result.

If each admitted placement of a particular translation can vary independently with all others fixed, the exact final projection L is determined by the settled set alone iff `L Bₘ … Bₖ₊₁ uᵢ` is constant over its allowed k, for every such translation. For necessity vary just one placement and compare outputs. For sufficiency sum the unchanged contributions. When placements are correlated, compare the total projected contributions over the jointly possible placement vectors. Even a full guarantee of exact eventual attribution of the settled set does not imply this path independence.

For one fresh two-coordinate swap, a delayed increment of the first coordinate can contribute to either final coordinate, depending on whether it acted before or after the swap. The final sum is the same. The exact first coordinate is different. A reference admitting both placements can preserve the sum without retaining the order, while the coordinate query needs more evidence or a stronger effect-order rule. This example has no guard ambiguity. With checks or occurrence-dependent replies, each such observation must separately match the reference history. [Condition for reordering attributed effects](Removing-order-between-work-unit-effects.md)

**Disposition.** An unresolved old effect need not block a future decision whose full observation and guard are proved independent of it. The proof can identify the preserved projection and the actual support of future operations. The old effect's own exact outcome and at-most-once delivery still require their own evidence. The current native full-cut guard does not provide the separated observation assumed here. [Old delivery and effect fate](Moving-unsettled-delivery-between-effect-owners.md) · [Native shared blocker](Which-pending-gate-stops-native-progress.md)

**Basis and cheapest falsifier.** These are hand deductions for finite linear observations and fixed affine effect rules. Hold retained history fixed and choose two allowed dispositions differing only in a pending coordinate. Apply a legal fresh operation that carries that difference to a promised response or invariant, then compare the actual guarded answers. For the placement claim, use two valid placements of one translation with the same settled set. No new native or proof execution was run.
