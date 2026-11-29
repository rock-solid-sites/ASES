---
title: What can replace a retired-lane record?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Retained-information-in-the-bounded-model.md
  - docs/research/kernel-0/substrate-reduction/Reply-only-information.md
  - docs/research/kernel-0/Tenure-reuse-and-delayed-admission.md
last_updated: 2026-11-29
---

# What can replace a retired-lane record?

The exact grant/deny behavior of the four fixed non-reusing lanes requires 16 distinguishable retirement states even when every lane is inactive and all work bytes are identical. The distinction can be encoded in structure. A fixed issuance order can reduce how much retirement information exists at all, if the policy permits that change. A separate reuse policy can erase old history only after it has made old authority unobservable at the effect boundary.

## What was already resolved

The September [non-resurrection argument](https://github.com/rock-solid-sites/ASES/blob/00086d1722a22b481daa834b1e2b0f1a2d3e2b9e/docs/research/kernel-0/Kernel-0-Generalization.md#p1-old-grant-non-resurrection-any-authority-population) shows that finite bearer observations either exhaust or need a trusted condition permitting reuse. The later [delayed-admission result](../Tenure-reuse-and-delayed-admission.md#lower-bound-and-constructive-escape) gives the exact no-confusable-stale-delivery condition for an equality policy and shows why killing one source or emptying one queue fails. The [bounded state results](Retained-information-in-the-bounded-model.md) already derive the authority shapes. This investigation specifies the lower bound at one simple grant interface and locates what external proof could actually remove the history obligation.

## Arbitrary issuance requires an arbitrary spent set

With n independent named lanes, allow any unused lane to be issued while all lanes are inactive. A successful grant can be followed by retirement. An inactive lane can never be reissued once granted. Keep work/content unchanged by using only grants and retirement.

Every subset S of lane names is reachable as the issued set at an all-inactive cut. From that cut submit a grant to lane a. The result is success exactly when a∉S. Different subsets therefore have an immediate discriminating grant. Even a reply-only observer requires 2ⁿ distinguishable retained states at those cuts, across the full trusted boundary. A common origin, a full current rights mask and an issuance counter cannot encode which name was spent. With four lanes, the sixteen subsets are all valid under each pinned occupancy profile because the construction keeps at most one lane active at a time.

A one-time switch, mechanically spent path, well-founded substitute identity or external receipt can represent that storage. If a protected mechanism uses its own history to keep returning the specified denial, closing the path has retained the distinction there. The same lower bound survives moving it out of a register or out of a named Kernel component.

## Ordering the issuance policy reduces the distinction

Fix an immutable finite precedence order P of lane identities. A candidate can be issued iff it was unused and all of its strict predecessors have been issued. Require exact replies after each request, and still permit a successful grant to be retired before the next. At all-inactive cuts the issued set is a down-set of P. Every down-set is reachable by issuing its members in an order respecting precedence and retiring each before advancing.

The enabled grants are the minimal elements of the complement. In a finite order, every unused identity lies above an enabled one, including itself if already minimal. Conversely no spent identity can lie above an enabled one because the spent set is downward closed. The immediate grant/deny vector therefore determines the whole issued set, with no need for a raw state read. The minimum retained alphabet for these cuts is exactly the number of down-sets of P. One may retain a dense index of the down-set, an appropriate set of enabled elements, or prefix lengths in a fixed chain partition. This specializes the [earlier down-set counting result](../Reconstructing-a-cut-from-prepared-updates.md#exact-residual-information-given-a-durable-precedence-relation) to direct issue/deny observations at the admission boundary.

With a chain of n names there are only n+1 prefixes. A protected next-lane selector plus exhausted state suffices, and one need not update independent spent flags. With a stock of fixed paths, traversing a prefix can change available wiring instead of consulting a programmable lifecycle rule. The choice state still exists, and the original policy's arbitrary grant order is given up. With n unrelated lanes there are 2ⁿ down-sets and no such reduction. No new clock, globally ordered work log or processor is implied by retaining one monotone position in a static issuance structure.

## When the distinction can truly disappear

A changed profile can ask whether a new incarnation is authorized and whether any stale use is still possible, without promising that an old name is retired forever. Then the old issuance history can be forgotten once its complete effect-relevant paths can no longer present an observation confusable with the new incarnation. A protected authenticator can establish that with structurally disconnected obsolete paths, acknowledged path closure across every copy or immutable non-aliasing identities. This is the earlier delayed-admission condition. Its *negative* boundary is exact pinned non-reuse: merely proving that no old request survives does not permit success for a named grant that the pinned law requires to deny.

This distinction avoids counting a retired flag twice. A protected disconnection can both remove old continuations and represent spentness if a consumer can still distinguish them. It can remove historical storage only when no future required observation depends on the erased history. If a relay can deliver an old admitted-looking proposal, or an old producer retains the ability to mint an identical trustworthy observation, neither the semantic nor the trust reduction follows.

[IssuanceFrontier.lean](proofs/IssuanceFrontier.lean) proves reconstruction from enabled frontier for any ranked order and the independent-set distinguishability lemma. The case analysis supplies reachability and the encoding bounds. Physical irreversible wiring, channel closure and any reusable bearer implementation are outside these deductions.
