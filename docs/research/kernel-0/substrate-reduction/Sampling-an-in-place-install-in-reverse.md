---
title: Sampling an in-place install in reverse
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Reading-through-an-in-place-transform.md
  - docs/research/kernel-0/substrate-reduction/Write-order-and-evidence-for-configured-swaps.md
  - docs/research/kernel-0/Reading-a-current-snapshot-after-owner-separation.md
last_updated: 2026-12-01
---

# Sampling an in-place install in reverse

For a single ordered installation, taking one qualified sample of each cell in reverse write order yields the raw values of an actual intermediate cut. A projected old view can instead be decoded from samples whose tags match any allowed write prefix, even if that particular prefix never occurred in the actual order. The sample order can change the required witness from one field to half the image. [In-place read witnesses](Reading-through-an-in-place-transform.md) · [Configured swaps](Write-order-and-evidence-for-configured-swaps.md)

## One installation with truthful cell tags

Fix an installation whose writes are distinct events wᵢ. Each cell i starts with its old raw value and receives its final raw value at wᵢ, with a corresponding tag change. One qualified read rᵢ returns that cell's value and tag together. A tag identifies whether this write has occurred, even if old and final values agree. The writes respect a known partial order P. The collector reads each cell once in a fixed total order R. It uses the same surviving installation identity in all samples, with no later installation or reset during the scan. Every interleaving respecting P and R is possible in the bounded model. No elapsed-time bound or whole-image sample is assumed.

## Which tag vectors can a collector get?

Make a partial order Q by keeping the comparisons i<j of P for which the collector samples j before i in R. If j appears new under such a comparison, wᵢ precedes wⱼ which precedes rⱼ, and rᵢ is later. Hence i also appears new. The set of cells observed as new is always an order ideal of Q.

Every such ideal can actually be observed. For cells observed as old, impose `rᵢ → wᵢ`. For cells observed as new, impose `wⱼ → rⱼ`. Join those edges with the read and write orders. Any cycle must cross between reads and writes. A segment leaving the read order on an old sample i and returning on a new sample j requires i<j in P. Since the proposed new set is an ideal of Q, that pair cannot have j sampled before i. So each segment moving from reads through writes and back advances the read order, as do all segments within the read order. A cycle is impossible. A linear extension realizes the tag vector.

If the collector uses a reverse linear extension of P, Q is all of P. This choice admits the smallest tag-set family of all fixed once-per-cell sample orders, since every Q is a suborder of P. For a fixed total write order, the observed new set is therefore one of its prefixes. Its raw values belong to a real cut during the scan. The last included write was already performed by its own sample and the first excluded write still lay in the future at its sample. The interval between those writes intersects the scan interval. The empty and full prefixes use the analogous one-sided boundary.

For a partial write order, this reverse order can still yield an ideal never traversed by the actual installation if incomparable writes happened in a different order. For example, let A and B be incomparable and sample B old, then let B and A write, then sample A new. The ideal containing A alone is legal but absent from that history. Coherence of the hypothetical tagged image and acquisition of one actual raw cut are distinct targets.

## Decoding a stable authoritative value

For the fixed linear transform `y=Tx`, a tagged image with new set S is exactly Cₛx, even when there was no real raw cut having that set. Cₛ uses final rows of T on S and original identity rows elsewhere. A frozen linear witness Hx lets the collector return Lx for every allowed scan iff each feasible S supplies L in the row space of the stack of Cₛ and H. Sufficiency and necessity are the reconstruction and indistinguishability arguments applied to the actual tag-set family. All possible tagged images encode the same selected old value. A decoder can depend on the tags without knowing the intervening writer order. [Linear reconstruction through writes](Reading-through-an-in-place-transform.md)

For a current observation, first read the protected selected publication phase. A read that begins in the old phase may return its old view at that selection cut, given a witness and installation binding that remain usable until the scan finishes. A reader beginning in the new phase uses the already installed new view. The single-install profile excludes later reuse of the cell tags. In a repeated publisher, safe lifetime or a separate fail-closed reuse rule is still required. This construction uses local qualified value-and-tag samples and one actual selected phase. The latter cannot authorize a different consequential effect after an intervening authority change.

## The cost of following the writer

Write m disjoint swap pairs consecutively, with a fixed total order over all 2m cells. A reverse collector samples a prefix, which can have at most one open pair. One frozen field of evidence suffices as in the configured swaps result. A forward collector has no comparisons in Q and can see any subset of cells as new. In particular it can see the first endpoint of every pair new and the second endpoint old. Every pair's observed raw values then duplicate one old field and lose the other. The tagged image is compatible with |F|ᵐ different old images, so m field values of evidence are necessary on that scan. Keeping the sum of the two old fields for each pair achieves that bound, since at least one old field is available from every pair and its meaning is known from the tags. This exposes a cost of sample order even when the write order, logical update and protected pre-publication value are identical.

**Disposition.** Under a one-install tag and custody contract, a coherent full-image sampling primitive can be replaced by local samples in a qualified order for old-value reconstruction. A protected caller depending on a real raw cut across incomparable writes needs additional evidence. Costs of tags, old-witness lifetime and the actual selected phase remain separate.

**Basis and cheapest falsifier.** These are hand deductions. Hold a forward scanner between the two endpoints of each pair, and give it new-first and old-second samples with identical raw values for two different erased inputs. Reverse-order scans under the same writer restriction are the positive control. This argument assumes actual atomic tag-and-value samples, complete site observation and no reuse of installation identity during a scan. No implementation, experiment, or proof execution ran.
