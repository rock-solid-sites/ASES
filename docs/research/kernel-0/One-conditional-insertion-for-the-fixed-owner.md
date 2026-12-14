---
title: One conditional insertion for the fixed-route owner
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
last_updated: 2026-12-14
---

# One conditional insertion for the fixed-route owner

**Result.** For the [fixed-route owner](guarded-owner/owner.py) at [d53c027](https://github.com/rock-solid-sites/ASES/blob/d53c0275fc81fec689bbca2f381bfa456a332ece/docs/research/kernel-0/guarded-owner/owner.py), a single kind of durable mutation suffices. Insert one immutable fact if none of a prepared set of conflicting facts is present. No replacement of a stored value, deletion, global sequence, or separate counter update is needed. For each prepared mutation we can characterize exactly which extensions invalidate its successful result.

This paper argument concerns the logical owner, with fixed trusted routes and retained receipts. It does not replace the SQLite implementation or prove a universal minimal instruction set.

## What this adds

[Fixed transition structure](substrate-reduction/Fixed-transition-structure.md) already realizes a finite law with static routes. [Specialization](substrate-reduction/Specializing-the-transition-law.md) removes checks for a different initialized catalog. [Guarded acceptance](substrate-reduction/Guarded-acceptance-and-its-observation-boundary.md) already supplies the generic protected decision. [Stable decisions](substrate-reduction/Stable-decisions-without-revalidation.md) asks when preparation remains valid. The [Work Unit reconstruction](Kernel-Work-Unit-Reconstruction.md#8-prior-work-and-a-sharper-minimum-for-the-fixed-owner) counts the reachable committed views.

Here the change is to restrict the mutation itself. A new immutable fact must carry the complete effect. The atomic test has only negative membership conditions. We derive the invalidators from the actual owner operations and show why each is needed. This avoids appealing to an unrestricted transition interpreter inside the write primitive.

## Contract and costs

Assume the same fixed P routes 0, 1, 2 in increasing order, Q route 3, one trusted management channel, keys 0 through 9999 per position, a single nonreusable claim, and qualified storage without rollback. All offers retain their actual origin. Selection concerns P only. The owner internally prepares proposals from a coherent committed read during the call. Multiple preparations may overlap. Proposals cannot be forged, moved between calls or restored after losing their binding. Distributed effects, receipt release and route reuse are excluded.

Let F be a set of durable facts. The only state-changing instruction is

    tryInsert(f, B)
        if F intersects B, report retry without change
        otherwise publish F ∪ {f} durably and report installed

The test and publication have one indivisible cut. Include f in B. A mask B denotes a fixed finite set of fact identities, possibly encoded by indexed patterns. Its membership does not depend on mutable computation at the cut. Wide masks, coherent observation, reply generation, provenance, persistence and trusted preparation all cost something. We count mutation kinds and characterize conflicting extensions, not total instructions, silicon, or latency.

## Encoding and decoding

| Immutable fact | Meaning |
|---|---|
| R(b) | Management selected P route b. Initially no marker, so P is 0. Take the maximum marker or 0. Q is constant. |
| I(p,k,t,n) | Position p accepted increment key k on route t with exact result n. |
| C(p,k,t) | The unique claim was accepted under this binding with result zero. |
| S | The unique claim was settled. |

An occupied key is any I or C at (p,k). The current value is the number of I facts at p. The claim remains occupied after S. Decode the exact receipt relation, sorted snapshot, and settlement flag from these facts. Selecting 0→2 directly or via 1 may leave different marker sets with the same decoded view. The construction trades redundant history for a restricted write operation. It does not attain the information minimum merely by using one operation.

## Preparation and the exact forbidden sets

First run the source's validation and reply precedence on the read. A previously accepted key is checked **before** current route eligibility. An exact historical match returns retained and a different binding returns conflict. Neither writes. This matters even for X after Y has replaced it. A refused request or a read can take effect at that coherent read. Only a call that would mutate prepares an insertion.

| Successful preparation | Insert | Forbid any of these facts at publication |
|---|---|---|
| Select P from a to b, a < b | R(b) | Any R(c) with c > a |
| Increment at p from current t, free k, old value v | I(p,k,t,v+1) | Any higher P marker if p=P, any I at p with result v+1, any C at (p,k) |
| Claim at p from current t, free k, no claim | C(p,k,t) | Any higher P marker if p=P, any C anywhere, any I at (p,k) |
| Settle the matching unsettled claim | S | S |

A higher marker means a route strictly greater than t. That mask is empty at P route 2. Only valid management selections prepare R. If insertion fails, reread and recompute using the **original** request and authenticated route. An internal retry is never interpreted directly as a public denial. For example a concurrent increment on a different key may require a new ordinal and still succeed.

**Why an increment does not need a general duplicate-increment-key test.** At preparation k is unused. Any intervening increment at p, including one using k, must first occupy ordinal v+1. An intervening claim on k leaves the ordinal unchanged, so it needs a separate test. A claim on a different key does not interfere with the increment. The asymmetry follows from the source's two operations.

## Sufficiency and precision

Induct over successful publications. At initialization the decoded state is the source's initial state. Each insertion preserves strictly increasing route selection, contiguous increment ordinals per position, unique occupied keys, at most one claim, and settlement only after the claim. Reads and retries preserve all facts.

For a preparation at F₀ and a reachable extension F₁ before its attempted publication, compare the exact fresh transition, including reply, with executing the original request at F₁.

- Selection remains enabled exactly while its expected predecessor is current. An intervening selection can never return to it.
- An increment remains the same fresh acceptance exactly while its route is current, its key free and its next ordinal unchanged. The row detects precisely the negation of those conditions by monotonicity and contiguity.
- Claim needs unchanged eligibility, an unoccupied key and unused global claim capacity. The claim row detects precisely their failure. A counter change on another key is immaterial.
- Settlement has the same matching claim forever once prepared. Only a prior settlement changes the required reply from settled to retained.

Thus an empty intersection is equivalent to the same **fresh effect and attributed result** remaining valid. A previously installed identical fact changes the reply, so set idempotence alone is insufficient. Each successful publication matches one source step from the current decoded view. This gives a serial explanation in publication/read order, respecting completed-before-invoked calls. A process failure before publication leaves no effect, and one after publication preserves the effect with a possibly lost reply. The source's recovery and historical query rules still apply. No new exactly-once management retry contract is implied.

Every enabled call completes in isolation. With fair local execution, no repeated faults and only this finite non-recycling catalog, each failed attempt witnesses a new insertion since its own read. There are at most 2N receipt facts, two route markers and one settlement for N keys per position. Thus a single call cannot incur more than 2N+3 such failures. This does not supply service deadlines or scheduler fairness.

## Necessity within this representation

Each line gives an extension that would defeat a weaker mask while leaving the other named checks clear. Choose initially free distinct keys k and h, an available claim, and a replaceable P route where needed.

| Dropped distinction | Intervening action | Incorrect result |
|---|---|---|
| Expected route for selection | Another manager selects 0→1 before prepared 0→2 | A stale expected predecessor succeeds |
| Current P eligibility for either worker mutation | Select 0→1 before old route 0 publishes | A superseded worker creates a fresh effect |
| Next ordinal for increment | Increment h at the same position | Two different keys receive the same ordinal |
| Claim on increment key | Claim k at that position | One key acquires incompatible receipts |
| Global claim occupancy | Claim h at the other position | Two claims consume one capacity |
| Increment on claim key | Increment k at that position | One key acquires incompatible receipts |
| Settlement marker | Another authorized settlement succeeds | Two callers both report first settlement |

These witnesses require common legal continuations. At an exhausted route or saturated key space some extensions are impossible. The theorem is about the set of reachable invalidating extensions, not a minimum number of comparisons, indexes or columns. Different encodings may combine several predicates.

## Can we remove the conditional test itself?

With a trusted owner serializing the entire read, preparation and insertion, yes. A blind append is sufficient inside that exclusion interval. The serialization service then carries the decision responsibility.

As in the [shared-evidence lower bound](substrate-reduction/When-conflicts-need-shared-evidence.md), the conflicting calls must share some decision evidence. With overlapping preparations, blind union **and a success reply fixed at preparation** cannot work. Let P and Q each prepare the unique claim on an empty view. Each must succeed in isolation. If both blindly insert and report those successes, no serial ordering permits both replies. Even deterministic tie-breaking after publication cannot retract a success already delivered. This argument excludes that particular protocol. It leaves open arbitration before reply, serialized logs and other encodings.

**Next discriminating question.** What is the weakest coordination interface when no trusted sequencer is available and no owner may wait indefinitely for a failed peer? That changes the service contract. Do not assume that stronger fault model when assessing the fixed owner. Within the present profile, the useful formal target is the extension equivalence above, with the seven omission witnesses as negative controls.

**Evidence status.** Derived by source inspection. No solver, worker or native experiment was run. No design adoption is implied.
