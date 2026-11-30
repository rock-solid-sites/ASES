---
title: Proof target for a guarded continuing owner
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Kernel-0-Evidence-Packet.md
  - docs/research/kernel-0/Combining-current-authority-and-historical-results.md
  - docs/research/kernel-0/Releasing-receipts-along-a-partial-order.md
  - docs/research/kernel-0/substrate-reduction/Progress-with-optimistically-staged-effects.md
last_updated: 2026-12-01
---

# Proof target for a guarded continuing owner

A bounded owner can preserve Work Unit scope, selective replacement, historical replay and authorized receipt release using one guarded publication of a prepared view. The resulting implementation can omit released result records and a global order log when neither is part of an authorized observation. This report gives a reference and a compact implementation to compare, with distinct safety and positive service obligations.

## Reference profile

Fix a Work Unit with named positions, a set of protected application values and a declared owner failure envelope. A position's current bearer can be absent or one authenticated tenure. A bound input q carries a position, exact tenure, request key and immutable payload. Authentication and nonconfusable scope binding are trusted ingress premises. Protected selection survives the modeled loss and every current effect consults it under one custody boundary. The profile excludes effects that independently become authoritative before that boundary.

The public state has selected contents C, a position-to-current-tenure map G, an append-only map O of accepted keys with their exact binding and results, and a set I of released keys. A key is scoped over the bindings that the public protocol treats as one identity. Two different keys may describe the same data update. I is an ideal in a fixed declared release order. Its keys have already had accepted results. The reference keeps O even after release so that reclamation has a comparison oracle.

| Input | Exact reference transition |
| --- | --- |
| Fresh or repeated bound offer | If the key is in I, give the authorized terminal released answer without an effect. Otherwise, if the key is already in O, serve exact replay only for the authorized matching binding, or give the specified conflict or refusal. An absent key can mutate only under current G and the protected lawful effect rule on C. On success change C and add one bound result to O at the same acceptance. All other cases have no mutation. |
| Replace one position | Protected owner authority changes only that position in G. New authority is nonconfusable with any stale use that can still reach a guard. C, O and I stay fixed. Active support limits may require additional guards that must be explicit. |
| Release result detail | Take an authorized enlargement of I that is an ideal and includes only terminal keys, after the applicable consent. Its future replies change exactly for newly released keys. C and G stay fixed. |
| Current or historical query | Use one selected view and the permission appropriate to the query. Current data is a snapshot at that cut. Exact old-result queries respect the retained binding and I. Neither query creates current mutation authority. |
| Executor loss | Leave the selected owner view fixed. A ready complete offer whose custody is protected does not depend on this executor to finish. An incomplete offer has not blocked the owner. |

This profile preserves exact results for accepted effects while leaving whether to cache ordinary invalid denials unspecified beyond their immediate no-mutation requirement. A released reply is uniform over authorized queries of the released key. Its permission is derived from surviving namespace evidence. If a profile instead distinguishes an exact released payload or issuer, the required comparison evidence cannot be erased with the result. [Release observation comparison](What-receipt-release-is-allowed-to-forget.md) The profile promises scoped outcomes only. Queries of actual cross-owner ordering, durable unknown external outcomes, and unilateral loss of the current selector are distinct extensions.

## Candidate and simulation obligation

Keep the selected tuple `(C,G,I,O′)` with `O′=O restricted to keys outside I`. Stage an exact successor from the selected predecessor. While the successor is unselected, no effective consumer can mutate through it or infer acceptance from it. Under a protected owner step validate current authority and the reference rule, publish a fully available immutable successor, and emit the attributed result there. Conditioned on the primitive contract, a single protected selection can publish the new tuple. The owner may also use in-place installation behind a correct exclusion and recovery discipline.

At every free or observable boundary relate the candidate to the reference by equality of C, G and I and the restriction invariant for O′. For a bound offer:

1. On I the released guard gives the same reply and no mutation in either system. Looking for a saved result before that guard could make a deleted entry fresh.
2. Outside I, exact acceptance, replay and conflict agree because O′ includes every unreleased old result and its binding.
3. An absent, unreleased key uses the same current authorization and actual effect guard. Acceptance updates C and adds precisely the new reference binding. The prepared result cannot be accepted from an earlier predecessor whose intervening changes matter.

Replacement changes the same selector and preserves the restriction relation. Release enlarges I at publication; extra physical records hidden by I may be deleted afterwards. Exact restart must retain the same selected I when detail has been deleted. Internal preparations and cleanup erase from the trace when they cannot affect selected premises. The query and loss steps preserve the relation. Induction yields exact attributed public replies and current state for every finite accepted history. A repeat after replacement reads old accepted history without opening stale current execution authority.

The syntactic names Work Unit, Attachment Point and Execution need no distinct transition primitive here. A stable scope and position relation supplies continuing identities, and G supplies current execution authority. The result does retain those distinctions. A fixed scope profile can derive identities from protected configuration. Dynamic creation, movement or promised authority over previously issued references adds corresponding proof obligations.

## Positive service and controls for a proof target

- Under protected custody of complete ready descriptors, give each such descriptor a finite local service segment that reads and resolves current state. The [staging progress result](substrate-reduction/Progress-with-optimistically-staged-effects.md) shows why fair preparation-and-retry of an invalidatable image alone is insufficient.
- In one history accept an old append, replace its position, and replay the exact key. In a second, queue that key without acceptance, perform replacement first, and require refusal on delivery. Keep the other position's original bearer authorized and give it a positive control.
- Release one accepted result, lose the executor before physical reclamation, finish reclamation under the surviving selected cut, and deliver the old key. It must remain released. Keep an independent result unreleased as the positive replay control.
- Hold a preparation that has never become authoritative. Accept a different permitted update. Verify that the former preparation cannot erase the current update or masquerade as an accepted obligation. If the reference allows recomputing the same captured request, its effect uses the new current predecessor under the protected guard.

These are theorem statements and separating histories in the source model. A formal treatment can define the reference, compact state, step relation, observation map, invariant and discharging schedule independently. It should carry consequence events, rejection behavior and loss in the trace, rather than checking only final byte equality.

**Assurance.** The simulation is a hand proof for the specified single protected owner. It neither assumes nor proves a concrete storage or host correspondence. The effect boundary, freshness of authentication, trusted selection and local service are explicit premises. No formal checker, remote execution or experiment was used.
