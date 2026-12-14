---
title: Settlement across arbitrary fixed-owner histories
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
last_updated: 2026-12-14
---

# Settlement across arbitrary fixed-owner histories

**Result.** For the fixed owner with a single nonreusable claim, the worker and selection state can forget settlement. The full management interface cannot. Relative to the reachable composition view, exactly one additional Boolean distinction is necessary and sufficient when a claim exists. The important proof obligation is how every transition carries that distinction forward.

This is a paper argument following the [W6 repair](https://github.com/rock-solid-sites/ASES/blob/9916fdb17dd8c32a126e18f6ddb58fb083ce8cdf/docs/research/kernel-0/W6-verification-repair.md) at 9916fdb. It leaves that draft and its acceptance gates unchanged. The [composition input](https://github.com/rock-solid-sites/ASES/blob/9916fdb17dd8c32a126e18f6ddb58fb083ce8cdf/docs/research/kernel-0/guarded-owner/composition-standard-v2.smt2) models routes, private values, free capacity and receipts. The [selection input](https://github.com/rock-solid-sites/ASES/blob/9916fdb17dd8c32a126e18f6ddb58fb083ce8cdf/docs/research/kernel-0/guarded-owner/selection-frame-v2.smt2) includes claim and settlement for one selection. They use different sorts. Passing both suites does not itself establish the relation below.

## State relation

Take the committed logical state of [the owner](guarded-owner/owner.py) after initialization, with fixed channels, one writer, exact durable recovery, no receipt deletion, and no external settlement side effects. Consider complete valid requests in owner decision order. Omit message buffers, in-flight calls, wire errors and scheduling. A lost response does not undo a durable decision.

Write B = (routes, values, free, H), where H maps a position/key pair to an immutable receipt or empty. Let C(H) be the set of keys whose receipt operation is claim. Use a separate Boolean s for settlement.

For the owner projection require

1. C(H) has at most one member. The owner claim row is absent exactly when C(H) is empty. Otherwise its position and request equal the unique member.
2. free = 1 − |C(H)|. In particular settlement does not replenish capacity.
3. s is false without a claim. With a claim it is the row's settled flag.
4. Routes, values and receipt bindings agree pointwise. Map fixed endpoints to the actual originating routes. Use the provisioned native positions and key domain, and allow historical observation on the routes where the owner provides it.

The history key already supplies the claim identity. A second independent copy of that identity is unnecessary for this projection. The count is relative to B, not a bound on the complete implementation.

## Transition law and induction

For a normally resolved request a define firstSettle(B,s,a) to mean a valid authorized settle of the unique member of C(H) with s false. Let s′ = s OR firstSettle(B,s,a) for a published decision. A pre-publication interruption leaves the whole pair (B,s) unchanged.

| Request | Change in B | Settlement and result |
|---|---|---|
| Fresh permitted increment | Increment one value and record the exact binding | Preserve s. Return new ordinal |
| First permitted claim | Add one claim receipt and change free from 1 to 0 | s remains false. Return zero |
| Successful selection, including a skipped route | Update only the selected route | Preserve s and the claim binding |
| Same-key replay, conflict, refusal or history read | None | Preserve s. Return the applicable historical result or refusal |
| Settle wrong or absent key | None | Preserve s. Return denied |
| Settle matching key | None | Set true. Return settled on first change and retained thereafter |
| Snapshot | None | Return the decoded view, including the claim key and s |

Initially history is empty, capacity is one and no claim exists. Only a successful claim creates a claim receipt. Its guard requires the absence of a claim, and the owner publishes the receipt and claim row together. All other rows preserve that binding. A successful increment adds a nonclaim receipt. Only first settlement changes s. The table therefore preserves the relation by induction over any finite number of committed decisions. Exact recovery preserves whichever side of publication survived. This argument assumes whole durable publication and a faithful input mapping. It does not establish those premises from SQLite or the socket runtime.

The composition model's numeric replies collapse some native statuses. The table uses the source-level outcomes. An exact reply proof must refine that mapping separately, including the difference between a stale expected selection and a malformed request. Settlement is a stuttering step only after projecting away its management observation.

## Which observers need the bit?

Consider two reachable histories. In both X successfully claims P key 0. In only one the manager settles it. Both have identical B. A subsequent matching settle must return settled in the first and retained in the second. The same future request distinguishes the histories even if snapshot is removed. Hence no decoder from B alone suffices for the complete interface. The table supplies the matching upper bound.

Conversely, restrict future observations to worker offers, management selection and receipt history. In two related states with equal B and different s, every such request has identical guards, replies and successor B. Induction gives indistinguishability for every finite continuation over that alphabet. Even hidden settlement steps preserve B. Thus a worker-only proof may erase s provided the system actually keeps settlement from influencing these operations. A future change that releases capacity on settlement breaks the argument immediately.

## A counterexample to composing the two lemmas without a connecting invariant

Define a hypothetical implementation identical to the reference except that a successful increment on Q clears an existing settlement bit. Its projected B transitions are unchanged. Every selection separately preserves the complete predecessor, apart from its permitted route update. Yet the following legal history distinguishes the implementation.

| Step | Correct outcome | Mutant outcome |
|---|---|---|
| X claims P key 0 | accepted(0) | accepted(0) |
| Manager settles P key 0 | settled | settled |
| Q increments key 0 in its own namespace | accepted(1) | accepted(1) |
| Manager settles P key 0 again | retained | settled |

The first selection lemma is not exercised in this shortest cross-position example. Insert any legal P selection after step two to exercise it positively. It still passes. The two model projections therefore cannot alone exclude this mutant. This is not a claim that the existing explorer, whole native suite or owner exhibits the fault.

**Companion control.** Change the hypothetical Q increment to set an unsettled bit. Omit the first settle. Now the final response must be settled, while the mutant returns retained. A monotonicity assertion alone misses this direction. The precise obligation is both that first settlement is sufficient for the change and that it is necessary.

**Next formal obligation.** In one typed state model, prove the relation initially and for every action, including interruption before and after publication. Check both Q-increment mutants against the same property. Require a reachable active claim and an already settled claim as positive witnesses. Treat independent replay, solver confirmation and review of the W6 revision separately.

**Evidence status.** Source-derived, unmechanized. No new native execution, solver run or change to the reviewed owner. ISOLATE, CONNECT and ORDER remain the working hypothesis.
