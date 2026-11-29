---
title: What evidence makes a native owner's clear effect state trustworthy?
version: 0.1.0
program: ASES
layer: Research
document_type: Source Analysis
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Native-owner-selection-rollback-result.md
  - docs/research/kernel-0/Recoverable-owner-selection.md
  - docs/research/kernel-0/Settling-published-effects-below-the-journal-tail.md
last_updated: 2026-11-29
---

# What evidence makes a native owner's clear effect state trustworthy?

The native owner can have an empty pending set at a cut with a verified F4 effect missing from its selected map. R2 directly observed that cut. The later one-pending-effect guard uses only the selected F3 entries, so its check cannot detect the mismatch. A verified comparison of both ledgers can detect the lost entry when the F4 cut survives. Currentness of owner-only decisions still needs evidence at the owner boundary. [R2](Native-owner-selection-rollback-result.md) · [Later pending-admission profile](https://github.com/rock-solid-sites/ASES/blob/2358354c86a2b15e6ddbe81480d4c783a46e5a56/docs/research/phase-ii-native-pending-admission/IMPLEMENTATION-REPORT.md)

## How the actual checks divide

| Boundary | Checked in the pinned source |
| --- | --- |
| F3 open and attach | The selected owner's shape and custody identities, the F1/inventory bindings under the owner guard and an existing sink attachment. It does not compare the F3 effect map with the replayed F4 prefix. |
| F4 cold startup | The complete local journal cut and its replayed authority vector must equal the current cut read through the witness. The replay index retains exact accepted request IDs, including A in R2. The comparison contains no F3 effect map. |
| Native fresh admission in #98 | For a fresh key, the current native selection must satisfy the authority and material checks. The pending guard asks whether a selected owner entry has a status besides `published`. It does not inspect other entries in the F4 request index. |
| Native disposition in #98 | Child, accepted content and domain release use the same F3 pending test alongside other lifecycle and custody conditions. They perform no verification of a completed F4 cut. |
| Current exact retry | An indexed effect can be confirmed historically. The live settlement helper returns a mismatch if its selected owner entry is absent. This is a per-key check on the retried ID. |

These checks can all coexist with R2's ready sink and unresolved F3 outcome. For an otherwise allowed continuation, the missing entry would make the pending predicate return clear. This says which guard can be satisfied in that state. The admitted R2 matrix tested no fresh append, disposition or removal, and used #38 rather than #98. [Owner open and guard](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-ownership/native_owner.py#L164-L235) · [Attachment](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-ownership/native_sink.py#L157-L174) · [F4 startup](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-i-sol-integration/evidence/sources/receipt/research/phase-i-t18-sink-order-20261103/published-cut/cut_sink.py#L95-L104) · [Fresh guard and settlement](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-ownership/native_sink.py#L120-L135) · [Disposition](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-ownership/native_owner.py#L387-L460) · [Per-key settlement](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-ownership/native_sink.py#L176-L215)

## Clear has a two-sided evidence condition

Fix a single bound native domain and a coherent recovery cut. Assume complete, authenticated and unpruned F4 history for the declared effect class and scope. Index eligible witnessed acceptances by their stable keys. Compare the owner and witness entries using the exact payload identity and original event sequence within that attachment. An “all settled” assertion needs three checks.

1. F3 contains no unresolved effect entry.
2. Every accepted F4 event has the matching published F3 entry.
3. Every published F3 entry has its matching acceptance in the authenticated F4 cut.

The second check detects the missing owner entry in R2. The third detects an owner receipt retained without its corresponding acceptance, under a failure model that can lose the journal or witness separately. A mismatch of payload identity or sequence also breaks the equality. An unresolved F3 reservation with no F4 event may be a legitimate intermediate cut. It is still unresolved. Both directions plus the unresolved check are equivalent to exact equality of the selected F3 ledger and the witnessed acceptance map lifted to published entries. The [Lean proof](proofs/NativeEffectLedgerAgreement.lean) verifies the equivalence and counterexamples for one-sided checks. It assumes authentic input maps and does not supply them. A compaction profile would need an equivalent coverage certificate for its retired prefix.

## Where this check buys something

A consumer could use failure of the ledger comparison to enter observation-only recovery. An exact read can still attest an F4 outcome. Independently authorized settlement must handle a missing row differently from an authentic `local` row, whose guarded repair is already supported. A detached route that checks the full cut or a qualified authenticated prefix can prove an older effect; converting that historical fact into a new owner entry or a release still requires separately authorized owner changes. [Verified-prefix settlement](Settling-published-effects-below-the-journal-tail.md) · [Historical projection](Restoring-history-without-restoring-authority.md)

Even perfect ledger equality misses an eventless selected reservation that was rolled back on F3 and made no F4 entry. It also misses owner-only authority changes, such as an F3 seal with no F4 event. Use the comparison to validate effect agreement where a current owner selection and complete effect evidence can already be established. Fresh admission or custody release also requires owner currentness, closure of relevant prior effect routes and any separately backed obligations. Since new appends and owner changes can invalidate a prior comparison, the decisive gate needs a stable cut or proof that remains valid at commitment. A startup scan alone supplies no such guarantee. [Owner ambiguity and closure](Recoverable-owner-selection.md) · [Closure and final extent](Custody-at-an-admission-closed-cut.md)

**Continuation if selected.** Specify the chosen contract for current owner state first. Then compare a complete, settled control, the retained R2-shaped missing owner entry, a mismatched published entry, and a genuinely eventless retained reservation. Exercise historical observation and only the prospective operations covered by the selected profile. Verify the exact initial and final owner and witnessed cuts. Treat fresh admission, destructive disposition and missing-entry reconstruction as separate decisions under current admission.
