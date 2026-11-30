---
title: When can retries reuse the effect rule?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Receipt-retention-after-replacement.md
  - docs/research/kernel-0/substrate-reduction/When-physical-effects-can-merge.md
  - docs/research/kernel-0/Recovering-an-external-effect-without-an-outcome.md
related_documents:
  - docs/research/kernel-0/Combining-current-authority-and-historical-results.md
last_updated: 2026-12-01
---

# When can retries reuse the effect rule?

One operation can be idempotent when applied twice in succession and still be unsafe to replay after intervening authoritative work. A handler can omit particular receipt state only when its ordinary rule absorbs the duplicate at every allowed later state and can reproduce the reply and authority semantics. For some monotone updates this is provable. For exact replay after revocation, identical current data can hide a necessary historical distinction.

## Decision and model

The [effect merge result](When-physical-effects-can-merge.md) concerns distinct admitted offers resolved at a common snapshot. The [receipt retention result](../Receipt-retention-after-replacement.md) gives bounds when historical replies must survive. Here ask when the ordinary protected effect rule can serve a delayed copy of the **same** bound occurrence without consulting a saved per-occurrence result.

Fix a deterministic sequential owner profile and one exact request `q`, including its issuer, key, effect support and payload. A fresh admitted q has a guarded transition to state `F_q(s)` and returns `r`. A genuine duplicate after this acceptance has no new authoritative effect, returns exactly the retained r, and emits no further observable acceptance event. Any rejection or progress conditions required for the reply are part of the profile. A particular candidate uses only current trusted state and q. Its ordinary protected rule receives a later copy and may compute, return a reply or commit. It has no direct old acceptance marker in this comparison. Any accepted-effect metadata it already sees counts as retained information.

## Exact condition for ordinary replay

Fix an accepted occurrence from s with reply r. Consider every state `u` reachable from `F_q(s)` after a permitted suffix of other events, holding fixed the incoming duplicate binding. To replace the duplicate path by the ordinary rule, require in every such state:

1. The rule can return the original r through an admissible path.
2. It leaves the exact authoritative state u unchanged, or a state already proved equivalent for all required future observations and effects. There is no independently observable extra acceptance, charge, update, or notification.

These conditions are necessary for a candidate that uses that rule on every duplicate and promises exact replay. A state difference outside the chosen equivalence has a distinguishing future, and an additional acceptance is already a distinguishing event. A missing reply can violate the specified positive profile. They are sufficient by deleting duplicate steps from any finite concrete history. At each such step the projected reference state stays at u and the requested historical result agrees. With a quotient use a congruence that preserves subsequent steps and replies. Induction preserves all other actual acceptances and observations. Finite delivery and any required progress are separate premises on the ordinary rule and owner.

For exact state equality this can be checked with a post-acceptance invariant. The ordinary rule's no-change and same-reply conditions must hold initially after `F_q(s)` and be preserved by every allowed intervening transition while a duplicate can still arrive. The fact that `F_q(F_q(s))=F_q(s)` covers only the empty suffix.

## Three different replay contracts

**A destructive overwrite.** From zero, A sets a cell to one and receives success. B then sets it to zero. An ordinary replay of A writes one again. Set-to-one is idempotent, but it does not absorb this allowed suffix. A second observer can detect the additional change even if a later write restores the expected final value.

**A monotone contribution.** Let authoritative state be a join semilattice. A jointly mediated operation adds a fixed contribution d with `s ↦ s∨d`. All subsequent changes preserve `d≤u`. A repeat then changes no state. If the reply is a stable function of the bound q, a duplicate remains eligible for that reply, and the interface emits no independent per-delivery effect, the ordinary rule meets the invariant. The scope still needs to justify any required first-occurrence publication. Two distinct submitted keys that happen to contribute the same d can require separate attributed results.

**An old acceptance that survives revocation.** Take a state where the old authority is now inactive and the contribution d is present. In one history q was accepted before revocation. In another, a different authorized request supplied d and q was never accepted. Keep the current state and incoming q equal. Exact replay requires the old success in the first history. Fresh stale use requires refusal in the second. Returning success because the value is present loses the refusal. Rechecking only current permission loses the historical result. The actual acceptance must be reconstructible or supplied by a trustworthy result binding, even though the data update is monotone and repeating it would be a stutter.

In the third profile, a protected log `accepted(q)` is one carrier of the required distinction. An existing authoritative application state could already preserve it, for example by recording the exact original operation in an immutable structure. A surviving exact result supplied by an authorized consumer can also discharge part of the query. These alternatives move the information. They do not derive identity from matching content.

**Cheapest falsifier.** For the effect-only claim, choose an allowed intervening transition that makes a repeat change a current consequence. For the historical claim, keep the same contribution and current inactive authority and vary only whether the old key was previously accepted. Deliver that exact key and check both the old reply and absence of a new effect. The monotone positive control uses a repeat after another allowed contribution and checks for a stable reply with zero new accepted occurrences.

**Assurance.** These are hand deductions about the candidate rule and declared replay observations. They do not justify replay of a provider operation with unobserved side effects, prove effect durability, or establish progress under a stalled owner.
