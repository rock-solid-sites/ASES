---
title: Retained bindings for delayed prefix snapshots
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Publication-without-pausing-readers.md
  - docs/research/kernel-0/substrate-reduction/Logical-completion-for-the-pair-holder.md
  - docs/research/kernel-0/Reconstructing-a-cut-from-prepared-updates.md
last_updated: 2026-12-01
---

# Retained bindings for delayed prefix snapshots

An append-only image can reconstruct old snapshot values from its retained current contents. It still needs to distinguish which prefix each outstanding read captured. With `m` ordered outstanding captures and `N` appends, the exact additional binding alphabet has `binom(N+m,m)` possibilities at a cut where the final contents and capture order are known. Immutable publication and protected in-place appends can meet the same logical bound.

## Decision and evidence model

The decision is what must be retained for progress when writers can continue after protected snapshot capture and readers can delay delivery. [Earlier publication work](Publication-without-pausing-readers.md) shows when immutable meaning avoids read-side exclusion. An [earlier independent-pair result](https://github.com/rock-solid-sites/ASES/blob/96214ba075c96c02e3e9158b49e069bb941ad884/docs/research/kernel-0/substrate-reduction/Pair-holder-recovery-evidence.md#snapshot-capacity-under-stalled-delivery) counts independently variable past values when current state does not determine them. Here the retained current image supplies all past prefix values. The unresolved cost is the association with the named captures. The [prepared-cut counting result](../Reconstructing-a-cut-from-prepared-updates.md) counts possible committed subsets at recovery. The present observation is the tuple of pending exact snapshots.

Fix a single writer, an append-only sequence `L` of `N` observable entries, and the same set of `m` named reads still pending delivery. Each read has already taken and bound one protected capture. A later query for that name must return exactly the captured prefix, after later writes and after any caller loss within the profile. Keep all trusted inputs to that query constant apart from the evidence being counted. If the protocol exports a capture token to a surviving consumer, its contents count as available binding evidence. Replies distinguish by prefix length even if some appended entries have the same value. There is no requirement to report a distinct publication generation that leaves the prefix unchanged.

Assume a known partial order `P` on these capture identities, and that any interleaving of the captures with the fixed append sequence consistent with `P` is legal. In the total order case the order is supplied as side information, such as by fixed ordered slots. If the service itself has to remember the order, that is additional evidence or must be included in a less informed count.

## Exact number of binding states

For each read `r`, its capture length `l(r)` lies in `{0,…,N}`. When `r≤s` in `P`, `l(r)≤l(s)`. Every map with this property is reachable. Process the lengths in increasing order. At a given length, perform all captures assigned to it in any linear extension of their known order there. Then append to the next length. Strict order of capture events allows equal lengths because there need be no write between two captures.

At the common final image, two different maps require different replies for at least one of the same read names. With equal retained evidence and equal future query input, no guaranteed correct implementation can distinguish them. Thus the combined trusted protocol needs at least as many binding states as there are order-preserving maps from `P` to that chain. The same number suffices as an information bound: store the rank of the map in a fixed enumeration, and decode the exact length when a name is queried. This construction assumes accessible prefixes and may have an expensive encoder. It neither assumes nor needs a new primitive.

| Knowledge of capture order | Number of required binding states |
| --- | --- |
| Known total order on the fixed `m` slots | `binom(N+m,m)`. The nondecreasing lengths correspond to choosing `m` distinct positions from `1,…,N+m` by adding 1, 2, …, m in order. |
| No order information for the `m` names, with any capture order allowed | `(N+1)^m`. Every assignment to the names is reachable by scheduling captures at their assigned lengths. |
| Known independent chains of sizes `m₁,…,mₖ` with no order across chains | `∏ᵢ binom(N+mᵢ,mᵢ)`. The constraints factor, even though the chains read the same log. |

For a fixed-length representation the required bits are the ceiling of the base-two logarithm of this count. With fixed ordered slots and a bound on `N`, the rank representation can be updated online in principle. Decode the current tuple. Extension of `L` leaves prior lengths unchanged. A new capture records the current length in its eligible slot. Delivery removes the obligation if the contract permits subsequent forgetting. Re-encode against the new length and occupied-slot profile. Slot occupancy, request admission, and result retention after delivery have their own contracts and are held equal in the bound.

## What the two publication choices retain

An immutable selection can return a bound prefix reference from the protected capture and make later delivery independent of active writers. A protected in-place append can instead bind the exact old length at the capture cut, then recover that prefix from the current sequence. The latter needs a coherent capture against appends and a read interface whose length and entries mean the same immutable prefix. It can release the read's live exclusion once the binding is established. Both use one copy of the prefix data where the retained sequence supplies it. Both pay for the bindings unless they are already held by an authorized surviving consumer.

If a later action can overwrite or truncate the prefix, a length no longer determines the promised value. Two histories can have equal current contents and equal bound length with different promised old bytes. The old values must be pinned, copied, or recovered from other surviving evidence. If the read promises present authority rather than a historical snapshot, a binding to an old prefix is also insufficient. Validate at the later consequential use or explicitly retain the authority through it.

**Cheapest falsifier.** Keep the final log and pending names the same. In one history take a named capture immediately before an append, and in another take it just after that append, while respecting all other known order edges. Subsequent queries must return different prefixes. A current-root-only design fails that case. A positive control can delay an already bound read, extend the log, and deliver the exact older prefix after later work has progressed.

**Assurance.** The count and rank construction are hand deductions at a fixed observation cut and under the stated interleaving premise. They bound binding information, not append storage, write cost, atomic encoder updates or full recovery of the snapshot service. No new experiment or proof execution supports the claim.
