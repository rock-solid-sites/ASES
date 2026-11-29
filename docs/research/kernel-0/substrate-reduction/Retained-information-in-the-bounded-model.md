---
title: What information must the bounded Kernel-0 holder retain?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Specializing-the-transition-law.md
  - docs/research/kernel-0/State-elimination-under-partial-contracts.md
last_updated: 2026-11-29
---

# What information must the bounded Kernel-0 holder retain?

The three profiles need 14, 13 and 11 binary state bits respectively if the complete current state remains observable as in the direct RTL contract. These are tight representation bounds for those scoped state alphabets. The existing holder uses 22 authoritative bits and two additional reply bits. A dense recoding can reach the representation bounds, though it can add decoding and successor-selection logic. A physical minimum requires a different claim.

## What earlier evidence counted

The [direct RTL report](https://github.com/rock-solid-sites/ASES/blob/c03bf1c470e54f51c299cb3347c547eeeae0e5ce/docs/research/kernel-0/Kernel-0-Direct-RTL-Result.md#verification-evidence) reports exact independent counts of legal and reachable images in the pinned finite oracle. The proof below reconstructs both counts by shape, so the bits and representations in each bound can be inspected. The [earlier quotient result](../State-elimination-under-partial-contracts.md) permits further collapse when the promised observation interface is genuinely smaller. The complete decoder is kept here, and reply registers, transient capture state and the fault model are accounted for separately.

## Compact authority shapes

A zero rights mask can mean unused or retired. A positive rights mask means issued and live. Thus the issued bit and rights mask for a lane can be represented by one of nine semantic states: unused, retired, or active with one of seven nonzero three-bit masks. The left position contains at most one live lane among a0, a1 and a2. It can represent the occupied lane and its positive mask once. The other two lanes only need their unused-versus-retired status.

When a3 is delegated, it has nonzero rights included in the live parent's rights. The live left lane is unique, so the identity of a live parent can always be reconstructed from left occupancy and a single link-presence distinction. A delegated child cannot survive with zero rights or with a retired parent in the eager reference law. In the exclusive profile both positions cannot be active, so no parent link is ever live. There is no need to retain a parent field in that profile. In a nonexclusive profile, parent presence can matter even when child and parent masks are equal. From two states with the same work, masks and issued bits, restrict the left lane to zero. A linked a3 is disabled. An independently granted a3 remains eligible to perform its authorized work. This continuation distinguishes the link even at a consumer that only sees outcomes.

With no active left lane, the three left issued bits are independent and a3 has nine ordinary states. There are 8×9=72 authority images. With an active left lane in a nonexclusive profile:

- Choose its identity in three ways and which of the remaining two lanes are retired in four ways.
- For each nonzero parent mask R, a3 may take any of nine ordinary states, plus one linked state for each nonempty subset of R.
- Summed over R, the number of linked alternatives is 3³−2³=19. Each right is outside R, in R only, or in both R and the nonempty child mask. The subtracted terms cover empty child masks.

There are 72+12×(7×9+19)=1,056 nonexclusive authority images. In the exclusive profile, active left permits only the two inactive a3 states, giving 72+12×7×2=240. This counts the full ability to deny reuse and to distinguish directly granted from delegated authority. It does not retain the order in which retired lanes were first issued.

## Exact reachability argument

The absent image is unique. Establish initializes the work bits and content to zero. If no lane has ever been issued, no work transition can have changed them. The only reachable established image with zero issued bits is therefore the initialized one.

Every other legal established image is reachable. Before leaving any required lane permanently retired, a manager can grant a full mask and eventually restrict it to zero. A full mask supports every allowed work pair and either accepted content value. The following construction uses no lane that is unissued in the target.

1. If a left lane finishes live, retire all lanes that should end retired before installing the final live lanes. Then grant the final left lane full rights, set target work and content, and restrict it to its final mask.
2. If a3 finishes live alongside that left lane, either grant its independent rights directly or delegate its desired nonzero subset from the live parent. This case is nonexclusive.
3. If only a3 finishes live, retire the target's retired lanes first, then use a3 to set work and content with a full grant before restricting it to the final mask.
4. If neither position finishes live, use any lane that should be retired to set the target work and content while it has a full grant. Retire it and every other selected retired lane individually.

Retirement can be done with no other lane active, so it respects either occupancy profile. All work pairs used in the construction satisfy the selected profile. Independent and exclusive each have eight possible work/content images. Coupled has six.

| Profile | Authority images | All legal images | Reachable images | Minimum bits for the complete reachable current image |
| --- | ---: | ---: | ---: | ---: |
| Independent | 1,056 | 8,449 | 8,442 | 14 |
| Coupled | 1,056 | 6,337 | 6,332 | 13 |
| Exclusive | 240 | 1,921 | 1,914 | 11 |

Legal counts are one absent image plus the authority/work product. Reachable counts remove all work images except the initialized one for the authority case with no issued lanes. The result matches the pinned counts and explains exactly which 19 legal images are unreachable across the profiles. Even if the implementation is required to encode every legal image, the bit bounds stay the same.

## Tightness and meaning

A complete current read distinguishes any two distinct images. From a protected retained-state boundary with no additional trusted information, fewer than the stated number of binary bits cannot present distinct reads for all those reachable images. The argument counts distinguishable information across storage, wiring configuration if history-dependent, any trusted environment facts and any other retained source the decoder consults. It makes no claim about which component keeps the information.

A fixed enumerative encoding attains the bound. Place absence and the initialized image first. Rank the remaining authority shapes with the case order above. Within a nonexclusive active-left block, sort parent masks numerically, number the nine ordinary a3 states and then number the nonempty subsets of each parent. Pair each nonzero authority rank with the corresponding small work/content rank. A dense index and a fixed inverse reconstruct the entire authoritative image. The index can be the retained state of a fixed transducer with a statically defined transition law. This construction trades storage against decode and update logic. It does not change the number of required output values or promise a cheaper physical realization.

The bound can change with the observer. For example, when all four lanes are retired and no work effect remains possible, every catalog request denies. For a response-only consumer given no state read, those different work/content images have identical future replies and can share a representation in that part of the graph. A consumer that still needs to read accepted work distinguishes them immediately. Earlier ordinary permission and continuation histories also distinguish unused from retired, since a manager can grant a genuinely unused free lane and must deny reuse of a retired lane. Storage cannot be eliminated by silently removing one of these observations.

[BoundedState.lean](proofs/BoundedState.lean) checks the unique-parent inference, the differing surviving-rights control, the subset and image arithmetic, and the binary inequalities. The source-level construction supplies the reachability proof. No new RTL, synthesis, holder lifetime trial or physical state measurement is part of this result.
