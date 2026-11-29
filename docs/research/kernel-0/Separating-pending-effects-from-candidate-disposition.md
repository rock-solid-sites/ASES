---
title: Which same-domain operations does a pending native effect need to block?
version: 0.1.0
program: ASES
layer: Research
document_type: Source Analysis
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Qualifying-native-eventless-retirement.md
  - docs/research/kernel-0/Settling-published-effects-below-the-journal-tail.md
last_updated: 2026-11-29
---

# Which same-domain operations does a pending native effect need to block?

A Work Unit in the pinned native profile can prepare new unaccepted material after sealing with an eventless effect still pending. The same pending effect then blocks disposition of that new material. This source-derived history separates an actual dependency on earlier accepted work from the profile's domain-wide restrictions. It matters to consumers that need to release storage or make progress on unrelated obligations while an older outcome remains unresolved. [Pending-admission profile](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-pending-admission/IMPLEMENTATION-REPORT.md)

## A candidate created after admissible appends have closed

In the recorded A1/A6 history, A retains a reservation with no journal event, and the native seal succeeds while A remains unresolved. It closes the relevant native admission epoch under the owner guard. A6 tested that the child could not be disposed. The following continuation follows from the selected source and has no runtime receipt. [Observed A1 and A6](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-pending-admission/IMPLEMENTATION-REPORT.md) · [Seal boundary and premises](Qualifying-native-eventless-retirement.md)

1. In that live but sealed domain, an independently authorized owner prepares B using the existing bounded `prepare_candidate` path. Assume normal inventory and protected-publication success. The operation stores B under a fresh material name, selects an unaccepted preparation and leaves the registration and effect records unchanged. Its branch has no pending guard. B did not exist at any eligible native append for A before this seal. Its name is allocated outside those already present in the inventory or retained unknown-disposition records. [Candidate and name allocation](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-ownership/native_owner.py#L294-L343)
2. While the domain is still sealed, the same authorized owner requests to dispose of B. It is an inventoried unaccepted candidate. Its name belongs to no live registration. The path refuses `pending-in-domain-effect` before examining those candidate-specific checks. This refusal follows even with B's correct bytes and catalog row. [Candidate disposition](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-ownership/native_owner.py#L387-L412)
3. The cleanup path for candidates only handles previously selected dispositions. Preparation supplies no such selection. A6 supplies evidence that the available repair operations did not settle the eventless A. Therefore, under the same retained pending state, preparation and the two ordinary cleanup routes leave B retained. This conclusion is for the stated routes and continued pending condition. [Cleanup source](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-ownership/native_owner.py#L432-L450) · [Eventless repair controls](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-pending-admission/IMPLEMENTATION-REPORT.md)

This is also a stricter adequacy discriminator than A3. A3 demonstrated progress for a separate owner while A was pending. It supplies no same-domain progress guarantee. The native profile admits only the fixed current descendant for its measured effect path, so the existing A/B effect cases give no example of two physically independent protected appends within one owner. The later unaccepted candidate gives a concrete same-domain case while retaining those limits.

## What a narrower rule would have to preserve

At a coherent cut, let X contain the facts changed by disposing B and K contain the unresolved effect and all material or evidence needed for its lawful outcomes and repair. If the invariant factors into predicates on X and K, disposition only changes X, and any permitted resolution only changes K, either order reaches the same pair of successor states. A disposition proved valid on X can then proceed while the actual compatible K remains unknown. The [Lean proof](proofs/PendingEffectScope.lean) checks preservation and commutation for partial operations under this factorization.

This proof requires demonstrated physical and evidentiary independence. Two writes to different files may still interact when a proof validates a shared inventory, a selected owner record supplies currentness, a backing quota is shared, or a recovery identity changes. For this candidate, the strict detached validator checks the retained accepted registration, its catalog row, the F1 retained pair, the two historical owner records and the sink attachment. It does not use a later unaccepted B as backing for those checks. The actual owner and inventory transitions still use shared locks and publication. A proposed narrower policy must preserve those operations' consistency and retry behavior, including interruption after the owner selects B's disposition and before physical cleanup. This is an obligation for the changed profile. Existing child, accepted-content and domain-removal checks have different dependencies. [Detached validation](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-publication-reconcile/reconcile.py#L223-L312) · [Shared owner guard](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-ownership/native_owner.py#L212-L242)

## Foundational consequence

September's guarded-effect semantics allows a request to remain pending without a progress guarantee. A safety-only profile can therefore keep this conservative rule and state its availability limit. A consumer that promises eventual same-domain disposal of unrelated candidates under continued management access needs an additional progress condition or a scope-aware rule. An abstract preparatory request that leaves unrelated eligibility intact also cannot simply be equated with a selected reservation that immediately changes fresh admission and disposition. That distinction belongs in the profile mapping and has no implication that a new universal Kernel primitive is required. [September semantics](https://github.com/rock-solid-sites/ASES/blob/00086d1722a22b481daa834b1e2b0f1a2d3e2b9e/docs/research/kernel-0/Kernel-0-Abstract-Semantics.md#L19-L54) · [Recovered build and Work Unit lineage](https://github.com/rock-solid-sites/ASES/blob/d8c34716/docs/research/historical-idea-recovery/RESEARCH-QUESTIONS.md#r124--kernel-assurance-lineage-work-unit-policy-and-evidence-gated-sequencing)

**Continuation if selected.** Preserve the A1/A6 state and compare newly prepared B under a no-pending control and a pending A. A qualifying narrower-profile success would check B's authorized physical disposition and catalog state, unchanged A status, journal, witness, accepted registration and historical proof, and unchanged refusal for a dependent child. Keep the reopen and cleanup cut between logical disposition and physical deletion. A same-domain independent-effect promise would need its own effect kind and evidence boundary. These runtime cases have not been admitted.
