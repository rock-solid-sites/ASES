---
title: Releasing separate supports after one publication
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Logical-completion-for-the-pair-holder.md
  - docs/research/kernel-0/substrate-reduction/Ordering-overlapping-supports.md
  - docs/research/kernel-0/Separating-pending-effects-from-candidate-disposition.md
  - docs/research/kernel-0/Which-gates-must-fence.md
last_updated: 2026-12-01
---

# Releasing separate supports after one publication

A whole attributed publication can precede different release times for its supports. After the publication, a later operation can use a released support while an earlier operation is still retiring elsewhere. The release condition is that the earlier operation's remaining actions cannot interfere with the new use under its actual current authority and observation contract. This can preserve one whole reference history without treating every overlap as a common lifetime.

## Decision and model

The decision is whether an overlapping operation must inherit the whole completion lifetime of its predecessor. The earlier [support-order criterion](Ordering-overlapping-supports.md) tests whether local histories can have one global order. The [pending native effect result](../Separating-pending-effects-from-candidate-disposition.md) separates unrelated disposal in a common domain. This report gives a constructive condition for releasing only part of the support of the **same** attributed publication and retaining a whole serial reference history.

Fix a finite set of named scopes, a sequential reference of guarded operations and complete protected capture descriptors. Each operation has an interaction support containing every scope used by its guard, predecessor and successor, observation contract and relevant resource or authority constraints. A read using two scopes includes both even if it changes neither. A global receipt log, shared quota or joint authorization observation can enlarge the support. Complete support is a trusted specification premise. If support depends on unprotected current facts, reserve a covering set and validate inside it before using a smaller one.

Use exclusive reservations for this construction. An admitted operation holds all its scopes before computing the effect and throughout its one attributed publication. The publication is enabled only after all values and effects promised at that cut actually hold. Existing uses whose current observations could cross installation have been drained, pinned or isolated before installation. The service may defer an operation that cannot acquire its support. Outcome delivery can be distinct from the attributed acceptance at publication.

Call a postpublication action a **remaining action** if it can still deliver a result, release a resource, affect an authorized use, or change an input used by a later guard. Some remaining actions represent already authorized obligations and can lawfully outlive new admission. Their permissible projections are part of the reference. A stage name or receipt source does not settle this distinction.

## Release rule and refinement

At publication, separate the established effect from the unresolved remaining actions. Until release of a scope, its reservation continues to guard against a conflicting use. To release a subset `G` of the held scopes, establish both conditions:

1. Each new use of `G` will observe the established published view or a later legitimate view. No in-flight update or observation from the retiring operation can change current outcomes, authority checks or admissible replies on a released scope. An immutable historical response with its own binding is permitted when the reference permits it.
2. New uses of `G` cannot invalidate the promises the retiring operation still owes, or the value, authority or recovery evidence needed to discharge them. Old remaining actions start only from retained inputs or scopes still held. If they use a released scope, prove equivalence to an allowed reference action on that scope rather than assuming isolation.

A sufficient implementation test is to bound the read, write and authorization dependencies of all possible remaining actions by the still-held scopes plus protected immutable inputs, and to show result traffic is no longer a live input at released scopes. This tests the residual support, rather than the initial operation's whole support. It is conservative when a shared value is provably irrelevant or old traffic is fenced. Use an event at the consequence that certifies the disposition. A source-side indication that only a local sender shut down is insufficient for an independently deliverable action.

**Safety proof.** Order publications by their actual protected acceptance events in a concrete event history. A later operation can rely on an earlier publication on a shared scope only after that scope was released. On every scope in its support it holds custody throughout its guard, installation and seal. Earlier published effects are either available there or were isolated by an allowed observation contract. An earlier unfinished operation on a different scope cannot affect this guard or outcome by completeness of support and the release conditions. No unpublished operation can change a visible field within this protected use. Therefore each publication computes the next reference step from the protected predecessor and emits its exact attributed result. Reading at a protected acceptance cut is the same argument for a no-write operation. Old remaining actions and local intermediate steps erase from this projection or project as their separately allowed historical deliveries. Induct on the finite ordered list of acceptances.

The proof requires no runtime-wide clock or publication order log. The order is a witness extracted from actual actions in the model. The construction also does not prove that arbitrary independent local event streams already have a shared ordering. Reservation acquisition supplies the order where operations interact.

**Positive traversal.** For a finite sequential list, deliver the required primitive effects and closure events, then take each enabled publication and release. If a source can disappear after capture, the surviving holders own these steps and the declared retained inputs. For concurrent acquisition, a fixed scope order prevents a cycle of lock waits under the additional premises that holders acquire in that order and published remaining actions do not acquire new locks. A wait chain through partially acquired scopes has strictly increasing next locks at the owners it reaches, so it cannot cycle. Eventual progress still needs the stated delivery and scheduling assumptions. The smaller independent positive case needs less. If a scope has been released, a new operation using only it can complete while work on a different still-held scope remains paused, assuming the new service and its scheduling are independent of the pause.

## Separating histories

| History | Consequence |
| --- | --- |
| A publishes a whole update on X and Y. Its late Y retirement has no X dependency. Release X after the seal and its local closure. B uses only X and completes before Y retirement. | The reference order is A then B. A joint X/Y use still waits for both scopes. This is a positive witness that the whole initial support need not have one retirement lifetime. |
| Same schedule, but A retains a delayed callback that can still use an old X approval, and B replaces that approval before the callback arrives. | Early X release can accept a stale effect even if the data shown at A's seal was already correct. The callback must be bound to an irrevocably accepted historical obligation, fenced at X, or kept within the reservation. |
| A's tail writes only Y but needs current X to decide which Y result or evidence is valid. B replaces X between A's seal and that decision. | Write-set disjointness misses interference in the reverse direction. Bind the exact X input before release if the reference allows a historical input. Otherwise keep X in the residual support. |
| A changes `00→11` and tries to release X before the one X/Y publication. B reads `X=1` and completes, then a later read sees `Y=0`. | If both reads share the reference order and there are no other writes, A must precede B yet follow the later read. An earlier terminal X installer supplies readiness. Publication still controls exposure. |

For a specific candidate, the cheapest falsifier of early release is a reachable old action that remains possible after release and a legitimate new use whose guard, attributed outcome or required progress it can change, or whose change can invalidate the old obligation. Schedule their decisive actions around the proposed release and compare with the declared reference. A projected proof that drops historical receipts or recovery dependencies may miss the difference.

**Assurance.** The construction and histories are hand arguments in the described event model. They reduce the lifetime of logical isolation under a complete support and closure proof. They do not supply a general minimum support algorithm, recovery through holder loss, global fairness, or implementation correspondence.
