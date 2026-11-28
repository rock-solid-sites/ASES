---
title: Can a rejected retry settle an older effect?
version: 0.1.0
program: ASES
layer: Research
document_type: Source Analysis
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Native-owner-selection-rollback-result.md
  - docs/research/kernel-0/Native-acceptance-and-recovery-boundaries.md
  - docs/research/kernel-0/Restoring-history-without-restoring-authority.md
last_updated: 2026-11-29
---

# Can a rejected retry settle an older effect?

In the pinned native composition, a sink-level request conflict and an owner-side settlement of an older effect are compatible. The source derives the two decisions from different conditions. This matters when a consumer interprets a rejection or observation as leaving every authoritative owner record unchanged. The original F4 packet only requires no new append or publication on conflict, and scopes historical observations to a trusted management boundary. [Original F4 packet](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-i-effect-retry/PACKET.md#L19-L58)

## What the composed source establishes

The F4 path returns a conflict on a known identifier with conflicting payload. The owner-outcome wrapper receives that status and reply from the inner path. Its settlement condition is that a submission names an indexed request. The condition does not inspect the returned conflict or require a successful exact observation. The selected owner side is then validated against the old stored event's payload and sequence, the bound journal, the native domain and a fresh witness check. Those checks protect the accuracy of reconciliation of the old effect. They are independent of whether the incoming submission was accepted. [F4 conflict return](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-i-effect-retry/candidate.py#L144-L161) · [Owner wrapper and guard](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-ii-native-ownership/native_sink.py#L239-L262)

If the older effect meets all checks and the owner record is still `local` (or suitably `reserved`), settlement can select a new F3 record with status `published`. It leaves the F4 outcome code unchanged. This is a source-level consequence of the call chain, conditional on the retained valid effect and owner prerequisites. The admitted R1 matrix exercised such prerequisites on a **successful exact** retry. It did not exercise a conflict during settlement. An already published F3 record takes the read-only replay branch, and an eventless reservation cannot be settled through this indexed-event path. [Native settlement decision](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-ii-native-ownership/native_sink.py#L171-L210) · [R1 and R2 observed histories](Native-owner-selection-rollback-result.md)

The selected record affects more than displayed status. The native owner treats any non-published effect as pending for protected disposition. PR #98 also uses that predicate to prevent a fresh reservation, and leaves the owner-outcome wrapper in place. Moving a verified old effect out of the pending set changes which future operations can become eligible, subject to their remaining guards. This is therefore a poor candidate for an observation-only projection in a combined specification. [Disposition guard](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-ii-native-ownership/native_owner.py#L386-L402) · [Later pending-admission controls](https://github.com/rock-solid-sites/ASES/blob/2358354c86a2b15e6ddbe81480d4c783a46e5a56/docs/research/phase-ii-native-pending-admission/IMPLEMENTATION-REPORT.md)

## Which contract would judge that behavior?

**External-effect frame.** A refusal leaves the proposed fresh submission without an authoritative append or publication. An independently authorized repair of an earlier effect may still settle. This reading matches the narrow F4 negative control and the component's trusted management assumption. A combined observer has to distinguish the refusal from the independent settlement, including how each is attributed.

**Request-wide frame.** A rejected or observation-only operation cannot itself initiate any selected owner mutation. The same source path fails that stronger frame when its settlement actually changes F3. One possible construction is a read-only status projection plus an explicitly authorized reconciliation transition. A less intrusive variant can limit implicit reconciliation to successful bound operations if those operations are explicitly permitted to settle. That variant still needs a separate proof of observation authority. A failed disclosure or changed payload cannot be treated as permission merely because the original effect is authentic. An unrelated concurrent maintainer can still settle independently if the specification permits it. Request-wide framing is a claim about attributable effects, not global quiescence.

The distinction also affects verification. Retain the effect identity and original receipt, selected owner record before and after, and which authority covers each change. Checking only the journal bytes can establish the narrow frame and omit the owner mutation. Checking only a successful F4 status can miss missing owner settlement, as R2 already showed. The [Lean proof](proofs/SettlementReplySeparation.lean) checks the source-shaped distinction and a reply-gated alternative in an abstract model. It is not a proof of the Python composition.

**Disposition.** Choose who is entitled to request historical observations and whether that route may also initiate owner reconciliation. Apply that choice at the actual owner boundary before promising a joint negative result. This study used source and admitted prior captures. The new conflict-at-settlement case was not executed and any runtime verification needs separate admission.
