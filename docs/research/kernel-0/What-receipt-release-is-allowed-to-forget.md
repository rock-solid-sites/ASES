---
title: What receipt release is allowed to forget
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Releasing-receipts-along-a-partial-order.md
  - docs/research/kernel-0/Proof-target-for-a-guarded-continuing-owner.md
  - docs/research/kernel-0/Seal-state-under-policy-evolution.md
last_updated: 2026-12-01
---

# What receipt release is allowed to forget

Releasing a historical result only eliminates distinctions that future authorized queries no longer need. If the released response itself must distinguish the original payload or issuer, the owner may need a retained binding after deleting the result. A change to the release order must also preserve previously promised terminal answers.

## Decide what a released query may establish

The [release order construction](Releasing-receipts-along-a-partial-order.md) stores a durable released set alongside exact unreleased results. The [bounded owner target](Proof-target-for-a-guarded-continuing-owner.md) permits removal of old bindings only when the terminal guard and its observation authorization still work. Compare two profiles for the same authenticated request namespace:

| Profile after release | Requirement |
| --- | --- |
| Namespace-authorized terminal reply | Every authorized query of this released key returns the same released reply. The permission to observe that reply can be determined from surviving current or namespace evidence. None of these queries can perform a fresh effect. |
| Exact-old-binding terminal reply | A query supplies an original issuer or payload binding. The owner must distinguish the matching old binding from a different allowed query with the same released key, even though neither can perform any effect. |

The first profile needs the retained release disposition and its protected namespace permission. It need not remember the original result or payload check solely for this reply. The second retains an additional predicate on the old accepted binding. Testing key membership alone gives the wrong answer for an authorized comparison with a different payload or issuer. An authentic request can still request a false historical match.

If r released keys each had one of K possible old bindings, all K^r assignments are reachable with the same current contents and release disposition, and an authorized query can distinguish each assignment, at least K^r trusted evidence states are needed for that family. Pick a key where the old assignments differ and query one of them. Exact match and mismatch separate the histories. Freezing the old binding table suffices in this profile. An external authenticated proof available to every required comparison may replace local storage. If a content digest is used, its scope, collision policy and query guarantees change what is being proved.

The intended bound depends on allowed histories. For a separating family, use accepted requests that leave identical current application state while choosing distinct old descriptive bindings whose comparison is promised. A reference can avoid making these distinctions observable after consent. Such a change to replies needs actual authorization, and it is not a reason to erase already promised exact historical results.

## Changing the release order

Let I be the set whose keys have received the terminal released disposition. Let P and Q be the old and proposed new release orders on the same stable names. A migration that keeps every existing reply and treats I as an ideal of Q is possible at the cut if and only if I is a Q-ideal. If a new predecessor x lies outside I but its successor y lies inside, closing the gap by adding x would discard an unreleased answer without consent. Removing y could revive a released response or, worse, fresh authority. Those actions do not preserve the declared terminal contract.

If every P-ideal is reachable, a migration can preserve every old ideal without changed replies exactly when Q adds no ordering pair beyond P's transitive order. If every Q predecessor is already a P predecessor, every old ideal remains closed. Conversely for a newly added pair x below y in Q but not in P, take the old principal ideal of y. It contains y and omits x, so it violates Q.

There are other implementations if the revised policy permits them. It can grandfather the old released set, enforce the old terminal replies permanently and use Q only to validate future additions, without asserting the old set was a Q-ideal. It can delay migration until separately authorized releases fill the gaps. An old antichain must be decoded with its original order or equivalent retained evidence. Reinterpreting only the frontier names under Q can change actual membership, even when both orders were authentic. [Policy-evolution comparison](Seal-state-under-policy-evolution.md)

**Cheapest falsifiers.** For payload reclamation, hold release membership and current state fixed and vary one accepted old binding. Ask the same authorized comparison. For migration, select an old ideal that contains a new successor without its new prerequisite. Require both old terminal replies to remain correct and attempt a delayed fresh mutation on the released name. A safe migration can leave the stronger ideal rule inactive while preserving those replies.

**Assurance.** The information bound and migration criterion are hand deductions for the stated exact queries and stable namespace semantics. They do not establish that a release was authorized, an old key cannot alias a new namespace, or a real owner can preserve its selected disposition across loss. No experiment or proof execution was used.
