---
title: Moving unsettled delivery between effect owners
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Composing-a-continuing-owner-with-separate-effects.md
  - docs/research/kernel-0/Recovering-an-external-effect-without-an-outcome.md
  - docs/research/kernel-0/Custody-at-an-admission-closed-cut.md
  - docs/research/kernel-0/Changing-the-set-of-resource-owners.md
last_updated: 2026-12-01
---

# Moving unsettled delivery between effect owners

A fence at an old owner can prevent future delivery there without establishing whether delivery already occurred. Moving an unsettled part to another owner requires evidence of both facts, or a one-use effect primitive shared at the actual consequence. Moving a dispatcher or changing the current route cannot manufacture that evidence.

## Decision and model

The [separate effect composition](Composing-a-continuing-owner-with-separate-effects.md) freezes an owner for each accepted part. Consider a different profile in which one logical part may be delivered at any one of several certified owners. Its exact payload, entitlement, logical identity and required effect are fixed by the original accepted obligation. The eligible owners are interchangeable for an unused part under the selected contract. If an already applied part's owner or original result is observable, preserve that history at whichever owner actually applied it. Rebinding cannot rewrite the receipt.

At most one route is initially selected. Authorized recovery can move delivery permission away from an unusable but possibly still consequential old route. The logical reference permits exactly one application and, for valid obligations under the declared positive availability premises, requires eventual delivery or exact recognition of the prior accepted result. Outcomes and effects can survive a lost reply. Independent part copies can remain in flight. The proof covers this logical envelope without implying that an arbitrary provider supplies the required semantics.

## Closure is prospective

At owner X the actual effect may have occurred or may yet be unused. After an effective fence X cannot apply this part again or for the first time on the old delivery route. Consider two histories with the same selected root record and the same observed fence:

1. X applied before the fence and its terminal reply was lost.
2. X had never applied and its fence closed an unused route.

If surviving evidence does not distinguish them, executing at Y is required for positive completion in the second history, and would duplicate the effect in the first. A reply that claims old success without executing is also incorrect in the second. Deferral can be safe and may be unavoidable. It supplies no exact positive continuation for that indistinguishable pair. [Unknown external outcome](Recovering-an-external-effect-without-an-outcome.md)

The fence and old-outcome evidence have different roles. A precise old result is sufficient to preserve historical success but, without closure or local one-use enforcement, may leave old authority active. A precise no-effect sample **before** closure can become obsolete if X applies between the sample and the fence. An absence derived from a pruned ledger may mean that X did apply and later released the detail. It is not a terminal unused receipt.

## One safe transfer construction

Use a protected route selection bound to the part's original logical identity. At X atomically close the relevant effect path and obtain one of:

- `Applied(r)` for the exact original part. Bind the durable result to the original X effect. The root records or reconstructs completed delivery. It need not grant another route.
- `ClosedUnused` for the exact part and retired route incarnation. This must certify no past accepted effect and stable future exclusion for that route, including all old in-flight copies.
- Unavailable. Neither positive outcome follows, and the successor must not start another delivery under this transfer rule.

In the unused case publish a new protected route to Y. Y can accept only the exact part, bound to the newly selected route and its qualified local scope. Old X traffic still reaches a closed guard. Repeat retire-before-reissue for later moves. Authority to select Y does not change the effect's original identity or payload. Even if the parent executor has been replaced, this is movement of accepted work under its surviving owner's authority.

**Refinement.** Induct on completed moves. The only route capable of first acceptance is the selected one. An applied retired route contributes the permanent exact outcome and no further route acquires first-use permission. A certified unused retire transition adds no effect, excludes old delivery, and permits a successor route with the same undischarged part. Thus a first acceptance projects to one reference application and historical queries remain exact. Positive completion needs access to the qualified certificate and a live successor path. A fail-closed transfer is not a proof of recovery progress.

## When one-use authority can replace a per-route proof

If both owners use a common protected operation that consumes the exact part identity **at the effect** and supplies its authoritative outcome, the effect guard can exclude duplication across routes. The source does not need to reconstruct each route's past emptiness before redirecting the same identity. That common service must really bind the protected consume, effect and result under the declared losses.

A shared claim written before an independent external effect is weaker. Losing the claimant before that effect can leave the claim present with no application. Allowing Y to treat it as success loses the effect. Treating it as permission to try again can duplicate an effect if a reply was lost after application. A shared record written only after effects is weaker in the other direction, since both owners can start before that record exists. An exact independently idempotent effect with a bound receipt can refine the required service, but a unique identifier or elected dispatcher alone does not prove it.

The earlier [final extent result](Custody-at-an-admission-closed-cut.md) makes the same distinction for a retained prefix. This single-part profile turns it into an exact choice about whether the successor should *apply* anything, not just what contents it should copy. Live sharing of apply authority needs either external one-use semantics or a verified handoff cut. No new Kernel object is implied.

**Cheapest falsifier.** Hold the root descriptor and old closure receipt fixed, vary only whether X applied before closure, and withhold its terminal evidence. Require the proposed transfer to avoid duplication while fulfilling the valid unused case. Positive controls preserve an actual historical X result and separately move a certified unused part to Y.

**Assurance.** These are conditional hand deductions. They do not establish replacement of an arbitrary external provider, recoverability of an unknown external action or availability through loss of the only evidence owner. No experiment or formal proof ran.
