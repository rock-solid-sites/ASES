---
title: Separating a live continuing owner
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Proof-target-for-a-guarded-continuing-owner.md
  - docs/research/kernel-0/Custody-at-an-admission-closed-cut.md
  - docs/research/kernel-0/Moving-unsettled-delivery-between-effect-owners.md
  - docs/research/kernel-0/Which-pending-gate-stops-native-progress.md
last_updated: 2026-12-01
---

# Separating a live continuing owner

One protected owner can be split into independent effect owners when its ordinary decisions already factor through their separate current views. A successful split also has to retire the old writable paths and preserve promises already accepted at the old owner. Separate position names or local executors supply neither property by themselves. [Continuing owner](Proof-target-for-a-guarded-continuing-owner.md) · [Native shared gate](Which-pending-gate-stops-native-progress.md)

## A test for independent operation after the split

Fix a deterministic guarded reference owner and a proposed partition of operations among new owners. Admit only ordinary operations in this part of the comparison. For each owner i, let pᵢ(s) be the complete trusted view it retains of reference state s, including whatever local request identity, current authority and outcome evidence it uses. Distinguish its observable replies from the actual abstract effect. The reference does not expose shared current snapshots, common decision ranks or management that changes several views as an ordinary local operation. Such operations require separate treatment.

An operation assigned to i is independently implementable as a local state transition in this model if both of the following hold on the reachable reference states.

1. Its bound request and pᵢ(s) determine the required decision, the attributed reply, and the new pᵢ for an accepted operation. Every actual protected consequence assigned to the operation belongs to this owner and can be performed with those inputs.
2. Every other pⱼ remains unchanged by this operation. The views, their effects and a declared observation map cover all required consumer behavior for normal operation.

For necessity under the stated representation, consider two reachable states with the same local view and request. A local boundary cannot choose two different required replies or selected successors for them. It also cannot update another owner's current view independently of any action or shared binding that owner observes. The latter condition is on the trusted representation, so a derived cross-view field whose meaning can change without affecting the other owner's required interface need not be included there.

For sufficiency implement each local rule on its own protected boundary. Initially all views correspond to one reference state. Linearize actual local steps in a common schedule, ordering independent simultaneous steps arbitrarily when no observation constrains their relative order. After a step of owner i, the first condition gives exactly the corresponding result and local successor in the reference. The second preserves every other view. Induction gives the required replies and effects for the whole history. Conversely, under the assumed local progress and custody, any admissible sequential reference history lifts by servicing the designated owners in that order. There is no need to retain the witness interleaving if no required future observation asks for it. Reference operations that may have different results on a tied schedule need their own precedence and correspondence proof.

Tests that vary one remote field at a time can miss a real dependence. For example, only `(y,z)=(0,0)` and `(1,1)` may be reachable at remote owners under the same view of i. A decision at i based on y differs across those histories even though no reachable pair differs only in y or only in z. The relevant equivalence compares all reachable states sharing pᵢ(s). Trusted static configuration can be part of every pᵢ when it is stable through the asserted profile.

## Preserve the transition into the separated realization

Establish an admission-closed cut at the old owner for all retired effect paths. Bind every independently activated view to its exact projection of that cut, including protected material and lease or replay state that still matters. For each old accepted effect that is only partly settled, preserve its owner and actual redelivery condition, or transfer it with a qualified old-route outcome and fence. Treating an older prepared successor as the cut can lose an accepted obligation. Activating an independent replacement while an old write path can still bypass it can create two current authorities. [Admission-closed custody](Custody-at-an-admission-closed-cut.md) · [Moving unsettled delivery](Moving-unsettled-delivery-between-effect-owners.md)

For a bounded split with permitted deferral, one sufficient sequence is to close the old owner at the certified cut, retain the needed state and immutable inputs, and activate the new owners from their bound cut projections. Progress requires each promised effect to get access to its projection and actual guard. If scopes remain independently usable while others initialize, all still-servable operations must satisfy the factorization test across that period. If a consumer can query all current positions around one observable split, its cross-scope observation needs a coherent publication proof or a permitted deferral interval. [Common visible publication](Publishing-through-a-common-visible-effect.md)

The old outcome namespace can be an immutable observation service after separation if it never grants fresh authority. Routing new exact retries by shard can use authoritative binding to the original position, or a stable request namespace that already names it. Retaining an old outcome does not supply permission to retry at another owner's effect guard. If a whole obligation still carries one cancellation or exact aggregate result, the common decision boundary for that obligation might remain while ordinary per-owner actions separate.

**Disposition.** Splitting actual future admission changes where authority must be observed. It can leave a shared historical record, a shared management cut, or a scoped compound-obligation authority without putting either ordinary owner behind a global current-cut test. Applying the reduction to the native prototype still requires replacing or correctly settling the shared full-journal gate. This bounded migration proof establishes no native branch behavior.

**Basis and cheapest falsifier.** These are hand deductions for a declared finite state projection, actual protected local effects and an admission-closed migration. Hold one owner's view and exact new request fixed, vary reachable remote state, and test whether the required result differs. For migration, retain one valid late old delivery across the claimed cut and check the actual guard. An otherwise eligible unaffected operation during a separate owner's suspension provides the progress control. No migration or new native trial was run.
