---
title: Revising the order of accepted work
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Composing-a-continuing-owner-with-separate-effects.md
  - docs/research/kernel-0/Moving-unsettled-delivery-between-effect-owners.md
  - docs/research/kernel-0/Removing-order-between-work-unit-effects.md
  - docs/research/kernel-0/When-owner-evidence-proves-a-common-cut.md
last_updated: 2026-12-01
---

# Revising the order of accepted work

A Work Unit may keep accepting new definitions while an older accepted operation is still owed. A proposed new ordering can be compatible with that obligation's already-applied prefix and still eliminate its promised independent progress. The two checks have different evidence requirements. The continuing-owner reference can sidestep both changes by leaving earlier obligations bound to their original plans. [Accepted obligations and separate effects](Composing-a-continuing-owner-with-separate-effects.md)

## When an applied prefix can survive the revision

Fix one accepted obligation with a finite set of distinct permanent effects. The old plan orders them by an acyclic precedence graph P. All effects are owed, and revising the graph leaves their identities, inputs, attributed results and number of applications fixed. The contract already allows a protected revision of the ordering. Ask for a stronger revision that makes the complete execution history satisfy both the originally promised P and a proposed Q. Within this profile, precedence is the only constraint on schedules. Every structurally allowed next effect can eventually apply under full availability. Let D be the exact set already applied at the protected revision cut, let U be its complement, and use R for the union of the precedence edges from P and Q.

An actual prefix can be extended exactly when all three conditions hold.

1. No edge of R runs from U to D.
2. Every edge of R within D already follows the actual prefix order.
3. The graph of R within U is acyclic.

All three are necessary. A late predecessor cannot precede an effect that already happened. A completed pair cannot be reordered. A cycle in the remainder admits no first effect in that cycle. For sufficiency, take the actual prefix followed by any topological ordering of U. Every R edge then follows this concatenation. Existing old-plan validity can discharge older edges inside D. This derivation assumes that preserving an ordering already counts as a sufficient preservation of observed semantics. If a receipt also exposes a position in an independent log, an allowed ordering of effects alone need not preserve the receipt contract. [Order and inherently attributed observations](Removing-order-between-work-unit-effects.md)

If the completed order was not retained, check the second condition over every prefix compatible with the recovery evidence. In the bounded profile where a trusted precedence graph H on D generates exactly the possible old orders, every new required edge within D must be implied by the transitive closure of H. If an edge a→b is missing from the closure, adding b→a preserves acyclicity and yields a compatible historical order violating the revision. Conversely, every implied edge holds in all compatible orders. Existence of one compatible order would only require an acyclicity check after adding the new completed edges to H. That is too weak for certifying what actually happened. With two complete effects and no retained order, a newly required a→b has a feasible history and a violating history. Neither an equal applied set nor two correct terminal receipts settle the pair unless their evidence also orders it. [Receipt evidence and order](When-owner-evidence-proves-a-common-cut.md)

## What a protected prospective switch must enforce

A future-only revision may leave actual completed order under P. It still has to settle any proposed new predecessor of an already-completed part in its declared contract. Such an edge has no future effect to guard. For pending parts, a revision that publishes fresh rules only at the root can race an already-armed delivery. At the switch cut, let a and b be pending, with no old constraint requiring a before b. If a late old delivery can still apply b before a, publishing a→b leaves a forbidden schedule reachable. The new rule needs a check serialized with actual b application, or a cut at which old deliveries cannot produce the violating order. A fence that only closes new requests at the old submitter leaves the late-delivery history possible. [Closure at the actual effect owner](Moving-unsettled-delivery-between-effect-owners.md)

In the precedence-only profile this check can be limited to pending destinations whose *pending predecessor sets* grow under the transitive closure of R. If the pending predecessors of b are unchanged, old eligibility for b implies all newly relevant prerequisites at the cut and later, assuming terminal predecessors remain applied and the old guard enforces the old order throughout. If b gains a pending predecessor a that was incomparable to b in the old residual order, a legal old schedule exists with b before a. An already-armed delivery that permits that schedule must be reconciled or fenced. If the old order already required b before a, the proposed restriction has a residual cycle and fails the first analysis. This identifies which destinations can exhibit a forbidden schedule under the stipulated independent reachability. A shared enforcement boundary can cover several of them.

## Independent progress is a separate promise

Suppose the accepted plan promised that b would eventually apply whenever b and its old outstanding predecessors remain available, without requiring any other pending owner to recover. If the revision adds a distinct pending prerequisite a, allow all of b's old prerequisites to finish and leave a indefinitely unavailable. Each old premise for b is then met while the new rule denies b. The revised graph may be acyclic and correct whenever everyone returns. It fails the earlier progress promise. In the profile permitting arbitrary independent owner outages, preserving that specific progress promise requires that every pending prerequisite after revision already belong to the old prerequisite set, or that an independently justified effect mechanism discharges the new prerequisite under the old availability premise. If owners' availability is correlated, the implication must be checked against the actual allowed environment conditions.

**Disposition.** Keeping the accepted plan separate from newer definitions preserves its original continuation semantics. A protected amendment is a separate profile. Its proof must check past order where the amendment claims it, enforce newly required order at actual effects, and preserve each progress premise carried by the acceptance. No requirement for a particular schema version, controller or resident Execution follows.

**Basis and cheapest falsifier.** These are hand deductions for fixed effects with precedence-only scheduling and the stated guard and evidence assumptions. A discriminating history accepts independent a and b, publishes a→b while both are pending, then withholds a and delivers an old request for b. If b applies the new order fails. If it remains blocked under the old progress premise, that promise fails. Where no earlier independent progress was promised and the effect boundary excludes old delivery, the separating history does not apply. No native revision mechanism or run was qualified.
