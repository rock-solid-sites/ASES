---
title: Retained evidence for pending and settled parts
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Composing-a-continuing-owner-with-separate-effects.md
  - docs/research/kernel-0/Releasing-receipts-along-a-partial-order.md
  - docs/research/kernel-0/What-receipt-release-is-allowed-to-forget.md
related_documents:
  - docs/research/kernel-0/Cancelling-a-compound-obligation.md
  - docs/research/kernel-0/Moving-unsettled-delivery-between-effect-owners.md
last_updated: 2026-12-01
---

# Retained evidence for pending and settled parts

An accepted compound obligation can leave different effect owners waiting, applied, or eligible to forget receipt detail. Keeping the original root and current application values does not in general distinguish these states. The exact retained evidence depends on which part-level replies survive and on the legal order of release. In particular, forgetting a receipt can remove the exact result while leaving its delivery permanently spent.

## Decision and profile

The [continuing-owner construction](Composing-a-continuing-owner-with-separate-effects.md) needs a protected one-use decision at each actual part. The [release-order result](Releasing-receipts-along-a-partial-order.md) counts possible release dispositions when all results are already accepted. Here ask what additional state is needed while an accepted root may still have pending deliveries and results can be released independently.

Fix one visible accepted root a with m named parts at known effect owners. A part can be pending, applied with one of Kᵢ exact observable receipts, or released after application and authorized consent. A released part no longer owes a live exact receipt and can never apply again. Released status uniformly answers authorized part queries without implying a retained payload comparison. The model does not absorb cancelled unused parts into the same status. Assume the old delivery routes can still reach the actual guards where the reference expects a terminal released answer, and any passed first application must be distinguishable from repeated effect attempts.

Fix the current application state, original root, incoming query inputs and other surviving observations. For the parameterized witness, every allowed combination of part states must be reachable without changing those fixed observations. For example, distinct immutable receipt values may distinguish actions with equal projected application values. Results already available in independent surviving evidence count among the held-fixed facts or in the combined evidence budget, according to the comparison.

## Count the retained distinctions

Let P be a partial order constraining which **releases** can occur together. A permitted released set I is an ideal. For every i outside I, let pending and each of the Kᵢ exact terminal receipts be independently reachable, with no additional progress or authority constraints among those states. Then the exact additional binding alphabet at this cut has size

```text
Σ over I in J(P) of ∏ over i outside I of (1 + Kᵢ).
```

The choices of I distinguish the parts that must respond as released. Inside each fixed I the other coordinates distinguish pending from each applied result. If two state vectors yield the same combined trusted observations, a query for a part on which they differ must get the same answer despite requiring different responses. Thus every vector in this disjoint count needs its own available representation. Storing a rank in their fixed enumeration attains the **information** bound. It need not be the cheapest representation to update, query or protect across several owners.

With no release coupling the count is `∏ᵢ(Kᵢ+2)`. If release can occur only for the whole parent after all parts applied, reachable released sets are empty and full, giving `∏ᵢ(Kᵢ+1)+1` under the same pending and applied reachability premise. If only one aggregate result is observable and local guards are trusted to prevent repeat effects, the root need not distinguish all part queries itself. The local guard information can still be indispensable. These are conditional counts. A reference that caps live pending pieces or forces some parts to become terminal together changes the set of reachable vectors.

## Correct reclamation at the two boundaries

At an effect owner, releasing receipt detail must preserve enough authority to reject another first application for that identity. A protected retired set, effect-side fence against every surviving delivery, or independently exact idempotence proof can serve that purpose. A missing receipt row cannot double as both “unused” and “previously applied then erased” when the two cases need different actions. A form of idempotence that preserves only bytes also cannot protect an observable additional effect. [Replay criterion](substrate-reduction/When-can-retries-reuse-the-effect-rule.md)

At the continuing owner, an accepted part's exact outcome may remain needed for a still-owed compound reply even after no direct caller may query the part. Relinquishing its detail locally is safe only if the compound result retains an equivalent binding or its required observation has been explicitly changed. Preserve a protected atomic relationship between local release, actual old routes, and any evidence transferred to the surviving holder. A valid local released reply can coexist with a missing root-level history if this relationship was never established.

In this profile `Released` implies earlier application because release was authorized only after the terminal applied outcome. If a new policy also uses the word for cancelled unused parts, the same reported tag no longer certifies application. The root must receive one more distinguishing observation or weaken its completion promise. A state name gains its inference from the allowed transitions that produce it.

**Cheapest falsifiers.** Hold the compound root and current state fixed; vary one coordinate from pending to previously applied and released. Deliver the same old part. One case still owes its first effect while the other must never apply it again. Next hold the release fence fixed and vary an old exact receipt needed for a still-owed parent result. A design that preserves only spent status cannot produce both exact answers. A positive control transfers an exact result, retires the local details, and verifies the surviving compound answer plus no second application.

**Assurance.** This is a hand count and a conditional custody argument for defined observable dispositions and failure evidence. It does not prove an atomic effect-and-record implementation, complete transport closure, or a minimum number of native storage rows. No experiment or proof execution ran.
