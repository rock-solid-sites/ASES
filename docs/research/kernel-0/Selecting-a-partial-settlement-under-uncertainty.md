---
title: Selecting a partial settlement under uncertainty
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Cancelling-a-compound-obligation.md
  - docs/research/kernel-0/Choosing-a-closed-recovery-plan.md
  - docs/research/kernel-0/Budgeting-for-unresolved-external-attempts.md
  - docs/research/kernel-0/Moving-unsettled-delivery-between-effect-owners.md
last_updated: 2026-12-01
---

# Selecting a partial settlement under uncertainty

An authorized partial settlement can declare which exact parts remain owed and which may never apply. A bound on the number of effects that can occur does not always identify a safe exact selection. Recovery needs one selection compatible with all histories still possible at its decision cut. [Choosing a closed recovery plan](Choosing-a-closed-recovery-plan.md) · [Exposure bounds for unresolved attempts](Budgeting-for-unresolved-external-attempts.md)

## An exact selection at one recovery cut

Fix a continuing obligation and a finite set of distinct effect parts. The reference explicitly permits a protected choice of a final subset F from a family of legal subsets. After this choice each part in F remains owed until fulfilled, and no part outside F may have applied or be allowed to apply later. The reply certifies the chosen subset. A separate terminal result can certify actual fulfillment when that has happened. Whole cancellation has a different contract unless the empty set is a legal choice. Keep the complete set of histories consistent with the authenticated recovery observations nonempty.

For each such history h, form two sets under the declared effect and availability premises.

- M(h) contains each part that already applied or might still apply through an earlier armed path without further authorized release at this decision. An actual fence with complete no-application evidence can exclude its part from this set. Assume this independently possible old delivery is determined by the history and predecision controls, without depending on which other parts the root selects.
- D(h) contains each part already fulfilled or deliverable under the conditional continuation promise, with the exact binding and at-most-once rule. Assume parts in D(h) can jointly be carried whenever their set satisfies the declared plan policy. Shared capacity or eligibility constraints that do not factor into this test have to be part of that policy or checked jointly in each history.

Let M be the union of the M(h) and D the intersection of the D(h). A legal exact selection is possible at this cut iff some permitted F satisfies `M ⊆ F ⊆ D`. Every omitted part must be absent from every possible prior or outstanding unclosable effect. Every kept part must be fulfilled or have an actual qualifying continuation in every history. These are necessary by considering the histories that contradict each missing inclusion. They suffice in the stated model if the root's protected decision controls every other delivery and durably binds F. No omitted effect can have happened or remain independently reachable, and each kept part can meet the continuation promise. A partial implementation can acquire further qualifying evidence before making the choice. [Closure and prior effect during transfer](Moving-unsettled-delivery-between-effect-owners.md)

When being an order ideal is the only plan constraint, take the predecessor closure of M as the smallest candidate and check whether it fits inside D. For a nonfactorizing continuation model, each possible history instead supplies its own family of legal exact selections. The common-choice test takes their intersection. A per-history proposal computed after learning the history cannot justify an irrevocable earlier choice without that knowledge.

## A cap can survive while exact selection is unresolved

Let two parts be governed by an actual at-most-one effect primitive. Recovery knows exactly one applied and all old routes are now closed. Its retained observation is identical whether A or B was applied. The final count of one is settled. A reference permitting exactly one named part in F cannot select here, since M includes both parts. No simultaneous duplicate is needed for the counterexample. One bound receipt identifying the applied part resolves the choice. The receipt must match the actual effect and scope.

A weaker observation can return an exact projection q of the final applied set after qualified closure and settlement if q agrees on every remaining possible final set. In this example q can report the count. It cannot support an exact historical part query or authorize a retry on an omitted identity. Those actions need their own distinctions. The commitments to an exposure bound, an exact selected plan, and a historical projected result require different evidence.

## How much additional selection evidence is needed?

For a finite set of histories sharing the initial observations, let C(F) be the histories in which exact plan F is safe. A new truthful symbol can support one immediate hard decision only if all histories giving that symbol belong to one C(F). Therefore an alphabet permitting the decision in every history needs at least the minimum number of C(F) sets covering that history set. Conversely, if a qualified source can determine a covering class of the actual history and attest it to the decision, the index of such a class is sufficient. No complete history log is necessary under that premise. If an actual source cannot observe the required distinctions, the information bound gives no way to construct the certificate. A chosen proof value from a caller is useful only with checks grounding the claimed membership.

**Disposition.** Derive compulsory and available parts from actual effect evidence before optimizing a partial plan. Where a consumer only needs a settled projection, preserve that precise weaker observation. Scope claims of resource safety to possible realized totals, and scope claims of exact choice to one protected, compatible plan.

**Basis and cheapest falsifier.** These are hand deductions about a declared partial-settlement reference. Reach both one-effect histories with identical retained count and closed-route observations. A purported exact plan must choose differently in the two cases. A bound effect-owner receipt is the positive control. A new trial, external effect contract or partial cancellation feature remains outside this qualification.
