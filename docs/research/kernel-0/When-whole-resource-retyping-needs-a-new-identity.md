---
title: What identity must survive whole-resource retyping?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Conservation-under-authorized-resource-conversion.md
  - docs/research/kernel-0/Tenure-reuse-and-delayed-admission.md
  - docs/research/kernel-0/Combining-proofs-that-spend-authority.md
last_updated: 2026-11-29
---

# What identity must survive whole-resource retyping?

An allocator can conserve the number of resource units and still reactivate stale authority when a unit returns to an earlier kind. Conversely a whole-resource transformation can create a new live authority incarnation without allocating another independent physical root. The distinction supplies a conditional reduction for bounded resource profiles. [Conservation and unique backing](Conservation-under-authorized-resource-conversion.md) · [Tenure reuse](Tenure-reuse-and-delayed-admission.md)

## A structural conversion profile

Provision a finite set of immutable homogeneous backing identities. A physical unit is either permanently consumed or has one current kind and incarnation. A permitted whole-resource retype consumes the old incarnation and creates exactly one newer incarnation over the same unit. It must establish permission against the previous incarnation at the actual decision. Neither the operation nor any observer is allowed to copy, subdivide or merge physical backing in this profile. A terminal consumption leaves no successor. The set of allowed kind changes is given, and authentication and lease/time checks can still constrain any particular use.

One full representation creates a separate immutable lineage record for each incarnation, and retains all of them. A smaller representation keeps one selected record per physical root: current incarnation and kind, or permanently consumed. When lineage identity can be represented as (root, generation), a mapping from new distinct records to that pair is immediate along each one-successor chain. A representation using opaque names needs an authentic way to recover that relationship.

**Reduction.** For an interface asking only about current use, kind, whole retype and terminal consumption, the two representations agree under these premises. Initially the selected live entries match. A current-use check in either representation requires that the referenced root and incarnation match the one currently live, with the same kind and the other declared policy checks. Retyping advances the same selected lineage while replacing its kind; consumption empties that selection permanently. Each whole conversion preserves the at-most-one backing invariant by construction. Induction over effect decisions gives the same future observations. Generations must be distinguished as long as a stale reference can still reach the boundary. The Lean proof verifies monotone generation, terminal emptiness and non-revival of old eligibility.

## Discriminators and excluded promises

When a unit goes from kind A to B and back to A, its root and kind agree with the old grant. A kind-only check under the original identity would be unable to distinguish the two A incarnations despite a reachable old request. The positive control is a request authorized for the new A incarnation. The negative control is the still-deliverable old one. A durable consumed marker also cannot be safely replaced by an older live root record after rollback. Currentness of the selection must survive the agreed failure class independently of the structural induction.

The reduction does not provide per-incarnation historical reads, exact old receipts, old policy lineage, or split/merge semantics. If common obligations depend on who received a previous kind, its deleted record may carry required evidence. If a conversion can split a range, checking one successor per whole root is too restrictive; a candidate can use disjoint atom backing and prove whole coverage or explicit disposal. If physical capacity can be accessed outside the declared rooted units, conservation of the model says nothing about that path.

**Disposition.** Compare a kernel proposal under an explicit conversion grammar. One-to-one whole conversion can use protected lineage state without an authoritative aggregate counter. Extending the contract to physical rollback, arbitrary extent allocation or history retention adds proof obligations, not automatically a new primitive. The [Lean proof](proofs/WholeRetypeLineage.lean) checked the stated abstract obligations on Lean 4.19.0. No actual retyping mechanism was tested.
