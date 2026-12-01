---
title: Cancelling a compound obligation
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Composing-a-continuing-owner-with-separate-effects.md
  - docs/research/kernel-0/Recovering-cancellation-without-retaining-every-attempt.md
  - docs/research/kernel-0/Which-gates-must-fence.md
  - docs/research/kernel-0/Abortable-handover-and-catch-up.md
last_updated: 2026-12-01
---

# Cancelling a compound obligation

If an accepted obligation has several irreversible parts, independently cancelling each remaining part cannot implement a whole cancellation contract. Before reporting that no part occurred, the continuing owner needs both no prior effect and closure against later effect at every possible owner. A temporary hold can establish that cut without prematurely making cancellation irreversible at any individual owner.

## Decision and reference

The [continuing-owner composition](Composing-a-continuing-owner-with-separate-effects.md) preserves a frozen accepted obligation across replacement of its submitter. That reference does not promise cancellation of already accepted work. This report considers a bounded extension for one compound obligation with at most one cancellation decision and a fixed finite destination set.

Each part can have an irreversible, independently observable effect. If none has happened, the reference permits a protected whole cancellation, after which no part can happen. If any has happened, a whole cancellation must fail and the remaining parts remain owed under the original descriptor. There is no undo or “stop with a partial result” answer in this profile. Successful whole cancellation of an all-unused obligation must have a finite positive witness when authorities, gates and required delivery are available. The reference does not promise completion while any required gate is indefinitely inaccessible. A cancellation caller can disappear after the surviving root owns the request.

At each part owner, actual application is one protected effect associated with its unique part identity and durable local result. A durable local fence serializes against that application. It can attest the result already selected at that same boundary. Controls outside the guard, or a visible irreversible application with unknown local disposition, do not qualify as this primitive.

## Why independent cancellation is too strong

Let A apply its part. Delay that fact reaching the root. Let B receive an individual terminal reversal of permission and irreversibly mark its part cancelled. The root later sees `Applied(A), Cancelled(B)`. No whole terminal outcome is legal: success with no effects contradicts A, and continued fulfillment cannot deliver B. Authentic results from both owners have made the mismatch fully observable. Completeness of their responses does not make independent terminal choices compatible.

There is another failure even if every observed status said unused. Let the root sample B as unused before a durable effect-side fence prevents a delayed delivery. It declares success and then the old B delivery applies. Sampling no effect establishes the past at that sample. It gives no guarantee about the future. [Closure and stable absence](Recovering-cancellation-without-retaining-every-attempt.md)

## Hold pending decisions without choosing a partial outcome

Use a reversible effect-side hold and one protected root decision. During a hold, a part can have already applied or remain unused, but it cannot start a new application. The hold promises neither a terminal local cancellation nor destruction of a prepared binding.

1. The root freezes the exact obligation's member set and records one fresh cancellation attempt. It requests the hold at every participating owner that can still act or whose past outcome is needed.
2. Each owner serializes the hold with application of that exact part. It holds the actual admission path closed and returns a receipt bound to this parent, part and attempt, with `Unused` or its exact `Applied(r)`. Its admission cannot reopen based on older traffic. An unknown or incomplete result is unavailable evidence.
3. With all holds certified and all outcomes unused, the root selects `Cancelled` and the exact attributed reply. The effective hold on each unused part persists until a matching proof of that terminal closure is consumed. The owner can thereafter use a terminal no-effect disposition for the part.
4. If any bound historical result proves application, whole cancellation cannot succeed. The root can choose `Continue` under the original accepted descriptor without requiring all other unused receipts just to know this answer. Hold recipients resume only on the current protected decision for this attempt. A late hold request after this decision must be ignored or have a qualified catch-up path. The distinct delivery obligations and their terminal proofs remain available. A true completion still waits for every required result.

A simple realization freezes every owner before either terminal decision. The early failure observation in step four is a reduction for the answer, conditional on a correct release path. It does not let held gates resume from an unattributed reply. If effect-side closure or holder storage can roll back under the failure profile, the proof needs additional surviving phase and currentness evidence. [Repeated handover comparison](Abortable-handover-and-catch-up.md)

**Refinement.** Before the root decision, a held part's recorded past result cannot change. The unknown tails of unrelated parts can act only at their own guards. A selected whole cancellation follows certified unused holds for every part, so there is no preceding effect and no allowed new application; an independently deliverable part not in that coverage invalidates the argument. A continue decision backed by one actual applied fact does not cancel any unused part. Opening eligible paths under it preserves the accepted obligation and original exact identities. Thus erasing the intermediate holds leaves only allowed applies, one root cancellation or refusal, and any later completion. Surviving root custody supplies the terminal response independently of the submitter. Liveness still requires the primitive actions used by the continuation to finish.

## An earlier point of irrevocability can simplify the contract

A root that issues a single protected dispatch permission before any part starts can make cancellation race only with issuing that permission. Cancellation before issuance excludes every application by the owner guards. Once it issues, the accepted plan must be delivered under its usual contract. This can eliminate the multi-owner hold for the **earlier** cancellation boundary. It may report too late even when permission has issued but every part is still unused. Therefore it does not implement cancellation until the first actual irreversible effect. The operator-facing reply determines which closure the substrate owes.

**Cheapest falsifier.** Apply one part while its reply is withheld and try to cancel the whole obligation. A safe reference must retain the other delivery obligation. In the separate all-unused control, hold one part's actual fence back, keep all samples unused, and forbid successful cancellation until that path can no longer act. These controls also distinguish whole cancellation from an explicitly reported partial stop.

**Assurance.** This is a finite logical construction and counterexample, conditional on actual part-level effect serialization, complete membership and durable holds and decisions. It does not prove a restart algorithm for repeated attempts or unknown irreversible side effects. No experiment or proof execution ran.
