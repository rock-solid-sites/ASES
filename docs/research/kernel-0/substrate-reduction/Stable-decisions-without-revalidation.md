---
title: When can an earlier decision survive until the effect?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Minimum-revalidation-at-commit.md
  - docs/research/kernel-0/substrate-reduction/Withdrawal-without-descendant-writes.md
  - docs/research/kernel-0/substrate-reduction/Timing-obligations.md
last_updated: 2026-11-29
---

# When can an earlier decision survive until the effect?

Some earlier observations can discharge a current guard without sampling its facts again. This is exact when the permitted interference cannot change the selected reply or the meaning of the chosen effect at the actual cut. For the bounded law, absence of a permission on an already issued lane is permanent. Positive permission on that same lane can still be revoked.

## Treat the whole effect as a relative operation

The [earlier revalidation study](../Minimum-revalidation-at-commit.md) finds which fields distinguish different outcomes after interference. This investigation specializes the zero-revalidation case to physically bound effect paths. It distinguishes applying an allowed relative operation to current data from reinstalling a stale materialized image.

Fix one submitted offer q. At any current image s the reference gives a reply and a whole successor. A candidate implementation chooses one reply r and a fixed local effect path p. That path transforms whatever current state it is applied to, and its actual resulting behavior is part of the comparison. A denial uses the identity path. An authorized named setter can preserve all other fields structurally. A literal full-image replacement installs its chosen old materialization, regardless of what unrelated fields have since changed.

Let C contain exactly the states where the reference for q agrees with the pair consisting of r and p applied to the current state. From a protected preflight state u, perform no new guard checks before resolving. This is exact at all allowed effect cuts **if and only if** all states reachable under the permitted interference from u belong to C. An outside reachable state is a concrete counterexecution with the same preflight evidence. If the provenance or freshness of u is uncertain, use all reachable outcomes from all compatible preflight states. Selecting a correct r without preserving p is insufficient.

The set of good preflight states is the greatest forward-closed subset of C under the allowed interference. A state is in it exactly when no reachable cut leaves C. The set is forward-closed by transitivity. Every other forward-closed subset stays inside C and hence belongs to it. In a finite model this region can be determined once from the allowed transition graph, for example by ruling out all states that may reach a violated obligation. It need not be computed during execution. This is a proof of an opportunity to remove revalidation. A decode of the earlier trusted evidence or a physical path may realize it.

## Examples from the pinned law

- After a lane has been issued, its rights never grow in that incarnation. A particular missing right is therefore permanently unavailable. A reported catalog denial for that reason needs no fresh read of work bits or unrelated authority state. Static inactive paths may enforce no effect directly. A device still owes attribution if it promises a resolved denial.
- An unused lane with zero rights can be granted later. Its earlier missing right alone is insufficient for the same permanent denial. A past positive observation on an active lane can likewise become invalid after restriction or replacement.
- A grant to an already issued name remains forbidden in the fixed non-reuse policy. A grant to a fresh name may deny for lack of position vacancy and become permitted when another lane is retired. Those two denials should not share a trust claim about later currentness.
- An authorized independent setter has a small relative effect. Under interference that cannot remove its permission, it can write its designated target directly and leave unrelated current fields alone. Installing the complete successor from preflight could erase a valid intervening change to an untouched field. A coupled setter additionally needs the relevant opposite-field invariant to remain valid or to be read at the actual cut. A flip can use a fixed live toggle, but a stale assignment from a previous read is not the same operation.

## Independent observation times

If two exact predicates each persist from the cut where they were observed through the actual effect, both hold at that effect even if they were observed at different times. A shared timestamp or common snapshot read is unnecessary for that conjunction. The reduction needs a separate proof for each stability premise and for the binding of both to the same effect. Truth of each fact at some earlier time, with no persistence guarantee, gives no such proof. Separate unqualified approvals that refer to different targets likewise cannot be joined just by waiting.

This generalizes a static prohibition or permanent authorization without general runtime observation. The protected effect path still has to produce the correct current result and respect any use of an externally changing authority fact. An implementation cannot restore the earlier preflight state or relabel a stale effect as preceding invalidation when the observed history forbids that order.

[StableResolution.lean](proofs/StableResolution.lean) proves maximality and persistence of the stable region, conjunction across independently established stable predicates, and the monotone-absence rule. The pinned source and earlier specialization establish the bounded examples. This is a source and proof result. No formerly legitimate event was executed after a physical delay or actual revocation.
