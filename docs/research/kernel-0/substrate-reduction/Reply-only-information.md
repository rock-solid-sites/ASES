---
title: How much state can a reply-only interface forget?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Retained-information-in-the-bounded-model.md
  - docs/research/kernel-0/State-elimination-under-partial-contracts.md
last_updated: 2026-11-29
---

# How much state can a reply-only interface forget?

For the bounded reference law, a consumer that sees only commit and deny on submitted catalog requests needs exactly 2,057, 6,013 and 467 reachable distinguishable states for the independent, coupled and exclusive profiles. That is 12, 13 and 9 bits respectively. The reduction is conditional on removing every direct observation or external effect of work values. It cannot replace the complete current view required by the existing RTL evidence or justify forgetting accepted content that work must still retrieve.

## Observation contract

The input is an arbitrary sequential word of authentic proposals from the [pinned catalog](https://github.com/rock-solid-sites/ASES/blob/00086d1722a22b481daa834b1e2b0f1a2d3e2b9e/docs/research/kernel-0/kernel0_finite_model.py). The output is its word of commit and deny replies, in order, including a committed stutter. There is no full-state read, output of accepted work, external effect depending on discarded values, or hidden reset. Every request can be asked and has an exact reply. The [earlier quotient theorem](../State-elimination-under-partial-contracts.md#the-fully-specified-case) therefore applies. This report derives the equivalence classes rather than assuming that all reference fields must be observable.

## All authority information survives this observation change

The establish operation distinguishes absent from established. In an established state the right to set x to zero, set y to zero, or accept content zero can be probed by that named request on the lane. These effects always preserve the work invariant when authorized, so the three replies identify all current lane rights independently of the current work values.

For an inactive lane with differing issued status, restrict all lanes to zero, then ask management to grant to that lane. The only remaining grant difference is whether it is unused. Occupancy conflicts have been removed and issued status cannot be reset by restriction. For equal rights and issued bits but differing a3 linkage, revoke the unique live left lane and ask a3 to exercise one of its original rights. It succeeds only for the independently granted child. These suffixes show all distinct authority images remain distinguishable, even if the observer cannot read them directly. They use the exact finite policy, including authoritative grant and restriction requests.

## Exact work projection at fixed authority

Call X or Y *available in the future* if some current lane already holds that right or at least one lane is unused. The second alternative is enough because a manager can remove current occupancies, grant a full mask to an unused lane and preserve the work values while doing so. If all lanes have been issued, neither absent right can reappear. Attenuation only shrinks masks, and replacement, new grants and delegation all require a fresh target. Once one of these future-availability conditions becomes false it stays false.

- In the independent and exclusive profiles, x and y never affect an outcome. The work fields can be erased from the reply-only state. Accepted content affects a resume reply exactly when X is available in the future. Once it is unavailable, accepting content elsewhere cannot cause it to be observed by a subsequent reply.
- In the coupled profile, retain x when Y is available, and retain y and content when X is available. `set y=1` probes x and `set x=1` probes y. `resume(value=0)` probes content while keeping x=0, which is legal for either value of y. If the right is only future-available, first use the management operations described above. These tests distinguish every differing retained field.
- The reduced fields are sufficient for induction. For a set, flip or resume, the opposite field used by the coupled guard is retained whenever that command is authorized. On a legal predecessor a flip with the opposite bit one cannot succeed, and with it zero succeeds regardless of the target bit. A retained target bit is available if needed to compute its flipped value. The work pair proposal overwrites both fields and needs no old work value. Content accept overwrites content. Grant, restrict, replace and delegate have no work-dependent guards, and their new availability conditions can only select columns from the old projection. Denials preserve the same projected state.

Thus equivalent states have equal authority and the same visible projection above. Authority distinctions and every retained work difference have finite discriminating suffixes. This yields both bounds without relying on an empirical enumeration of transcripts.

## Counting the classes

With all lanes issued and m distinct rights permitted in all masks, a3 has 2ᵐ ordinary states if no left lane is active. It may be retired or have a nonempty independent mask. If a left lane is active, choose its identity in three ways. For each parent mask there are 2ᵐ ordinary child states and as many linked states as there are nonempty subsets of that mask. The total is

```text
nonexclusive: 2^m + 3 × ((2^m − 1) × 2^m + 3^m − 2^m)
exclusive:    2^m + 3 × (2^m − 1)
```

This gives 233 all-issued nonexclusive authority images, 55 with no X (or no Y), and 11 with neither. The corresponding exclusive no-X count is 13.

For the independent and exclusive profiles, there are two retained content choices for every authority image except the no-X all-issued cases. Counting the absent image and removing the unreachable nonzero content choice at the all-unused image cancel. This gives 2×1,056−55=2,057 and 2×240−13=467.

For coupled, the both-available case has six work classes, X-only has four, Y-only has two and neither has one. Among all-issued images the four counts are 134, 44, 44 and 11. Another 822 images with some unused lane and some issuance have both available. Absence and the initialized all-unused image contribute one class each. The sum is 2+6×(822+134)+4×44+2×44+11=6,013. The available work/content combinations used here are all reachable by the earlier [constructive reachability argument](Retained-information-in-the-bounded-model.md#exact-reachability-argument).

| Profile | Complete current image states | Exact reply-only states | Minimum reply-only bits |
| --- | ---: | ---: | ---: |
| Independent | 8,442 | 2,057 | 12 |
| Coupled | 6,332 | 6,013 | 13 |
| Exclusive | 1,914 | 467 | 9 |

[ReplyOnlyView.lean](proofs/ReplyOnlyView.lean) checks the work-step congruence for every work opcode, the effect of shrinking future availability, the work probes, and the counting arithmetic. The authority distinction and reachability proofs are given above and in the preceding report. No device or RTL was modified or exercised.

This shows why an inactive right can still justify retaining a value. If a fresh lane can later restore the probing ability, current silence cannot erase the future distinction. Conversely, repeated attempts to authorize an impossible probe do not justify storing its former outcome. Any adoption would have to check whether accepted work or an external protected observer consumes those erased values. In the existing complete-view profile it does.
