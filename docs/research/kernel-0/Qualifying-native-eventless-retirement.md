---
title: What would make native eventless retirement safe and useful?
version: 0.1.0
program: ASES
layer: Research
document_type: Source Analysis
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Recoverable-owner-selection.md
  - docs/research/kernel-0/Recovering-cancellation-without-retaining-every-attempt.md
  - docs/research/kernel-0/Separating-native-history-observation-from-maintenance.md
last_updated: 2026-11-29
---

# What would make native eventless retirement safe and useful?

The pinned owner has some of the mechanisms needed to close old admission, but its pending rule and request-identity rule give different reasons to retain an eventless reservation. Adding a terminal label alone would leave it pending. Erasing the record alone would lose the identity protection needed for a terminal cancellation. A useful retirement would have to bind the protected cut, the negative outcome and the new eligibility decision. [Closed-epoch response alternatives](Recovering-cancellation-without-retaining-every-attempt.md)

## Reusable source facts

- The live effect path acquires the protected owner session, checks its current native epoch, registration, selected policy and retained material, then keeps that session through the actual local journal append and the local owner callback. A selected seal advances the native epoch, clears ingress and makes units inactive. These operations use the same owner ordering boundary in the pinned implementation. This supplies a source argument for separating an append already admitted within the old session from one attempting to pass after the seal. It assumes the authentic owner record and its epoch remain current, and the request keeps its protected scope. [Guard and admission cut](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-ii-native-ownership/native_sink.py#L53-L149) · [Actual append and callback](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-i-effect-admission/admission_sink.py#L31-L38) · [Seal state updates](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-ii-native-ownership/native_owner.py#L464-L468)
- PR #98 A6 observed a successful seal with an eventless reservation, followed by refusal of child disposal and of both reconciliation routes. Available source branches still require a real indexed event and otherwise keep the reservation unresolved. The result proves the separation between closing new admission and resolving the prior record in that profile. [PR #98 captured results](https://github.com/rock-solid-sites/ASES/blob/2358354c86a2b15e6ddbe81480d4c783a46e5a56/docs/research/phase-ii-native-pending-admission/IMPLEMENTATION-REPORT.md)
- In the owner, `pending()` is true whenever any effect is not `published`. The removed-domain invariant also explicitly requires every remaining effect to be published. The later admission guard uses the pending predicate to block fresh reservations. Separately, the reserve function excludes an existing request key, and the sink's retry index derives from actual accepted events. A candidate `cancelled` marker would need deliberate changes to terminal checks and to the reply contract. Removing a marker for an outcome absent from the journal makes both lookup paths lose the old key. [Owner state and reservation checks](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-ii-native-ownership/native_owner.py#L175-L194) · [Pending and duplicate checks](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-ii-native-ownership/native_owner.py#L290-L313) · [Journal-derived lookup](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-i-effect-retry/candidate.py#L57-L111)

## A sufficient cut for a narrow native profile

For an eventless cancellation, make the relevant effect the original authorized local append, even where its publication or reply can be delayed. The final retained journal must then be complete for that authoritative append boundary. A qualified operation can exclude concurrent changes using the already evidenced writer exclusion and a protected owner decision. It must recheck the owner attachment, exact attempt identity, selected epoch and actual bound journal at that decision. No writer can subsequently commit with retired authority, including one whose old prepared request survived. If a known effect is present, preserve and reconcile it instead of cancelling. If the record is absent and a certified final prefix is incomplete or unavailable, keep the outcome unresolved. These are proposed proof obligations, not a new native operation. [Detached writer exclusion](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-ii-native-publication-reconcile/reconcile.py#L414-L457)

- **Exact selected history.** A trusted current selection must prove that the old key was issued. Closing paths and proving no F4 event cannot distinguish whether a staged F3 record ever became selected. If the old issuance survives, retain an outcome binding for the old key, distinguish it from published and allow a terminal cancellation to clear blocking predicates.
- **Uniform closed-epoch answer.** A protected epoch closure plus complete final effect evidence can justify one definite negative response for all unaccepted keys inside that epoch. This variant leaves open whether a particular key had been selected. It needs an actual namespace tied to the caller's logical request. Refreshing an envelope with a current epoch must not allow the same abandoned logical key to fall into a fresh namespace contrary to the promised reply. If a genuinely new operation is allowed, give it an explicitly new attempt identity.

Both clauses assume that no independent irreversible obligation was created on behalf of an eventless request. Any such obligation needs its own retained evidence and disposition. Advancing an unprotected epoch in a record that can roll back does not establish future exclusion. A native profile covering that fault needs a protected no-rollback selection witness or another proved source of terminal exclusion. None of these claims imply safe release of unrelated custody, provider resources or managerial authority. [Protected selection](Recoverable-owner-selection.md)

**Disposition.** Reuse the observed seal and detached reconciliation results for their respective cuts. Qualify the terminal reply and its actual namespace before changing storage. The [Lean proof](proofs/NativeRetirementContract.lean) verifies the difference between current pending semantics, key retention and a closed complete cut. A native implementation, authority decision and any separate trial remain open.
