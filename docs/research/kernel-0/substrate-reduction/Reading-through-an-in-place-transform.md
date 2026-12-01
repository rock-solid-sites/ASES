---
title: Reading through an in-place transform
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Surviving-content-at-handover.md
  - docs/research/kernel-0/substrate-reduction/Minimum-observer-pause-for-a-split-publication.md
  - docs/research/kernel-0/substrate-reduction/Publication-without-pausing-readers.md
  - docs/research/kernel-0/substrate-reduction/Recovery-evidence-before-an-in-place-install.md
last_updated: 2026-12-01
---

# Reading through an in-place transform

The raw cells of a partial installation can sometimes encode the previous authoritative view even as they acquire their final new values. In a bounded linear model, an exact condition determines which orders preserve that view without retained old bytes. Some reversible transforms have no safe one-cell first step under this rule. An extra scalar suffices for every size of a single permutation cycle, where the same transform without a buffer would require changing all its cells together. [Selective pause for exposed raw values](Minimum-observer-pause-for-a-split-publication.md) · [Recovery evidence for interrupted installations](Recovery-evidence-before-an-in-place-install.md)

## A current reader of one protected cut

Fix the old image x∈Fⁿ for any finite field F, a known linear transform T and the new image y=Tx. The allowed states range over all x. A staged write replaces one selected cell with its own final yᵢ, leaving the other cells alone. Each cell changes representation at most once. Write S for the indices already replaced and Cₛ for the matrix with row i of T in each position i∈S and identity row i otherwise. The raw image is Cₛx. The protected publication cut occurs after the final write. Before publication the required read is Lx, for a fixed public projection L. After publication it is Ly.

Assume a qualified read samples the actual raw image and its installed-set and publication evidence from one coherent cut. The set S is bound to the corresponding physical writes. In the fixed-order case an exact phase index can identify that set. Phases and the transform carry no additional content-dependent information. Admission and authority-consuming effects still go through their actual protected guards. The result is about decoding these reads. An unversioned read of multiple raw cells that can span different installation phases does not have the assumed cut.

## The exact read condition

At a fixed unpublished cut the old projected view is recoverable for all x exactly when every row of L lies in the row space of Cₛ. If it holds, an untrusted decoder can return DCₛx for a matrix D satisfying DCₛ=L. If it fails, some z has Cₛz=0 and Lz≠0. The states 0 and z give identical coherent raw snapshots and different required observations. This is the published linear reconstruction criterion with actual install phase as the source of the rows. Its use here preserves current views through a mutable installation. After publication the raw image is y and the required view is directly derivable. [Linear reconstruction from surviving rows](../Surviving-content-at-handover.md)

For a read of the whole old image, Cₛ must be nonsingular. Simultaneously permute rows and columns to put S first. The lower-left block is zero, the lower-right block is identity, and the upper-left block is T restricted to rows and columns in S. Consequently Cₛ is nonsingular exactly when the principal submatrix T[S,S] is nonsingular. There is a zero-buffer one-cell write order for the whole-current-read contract exactly when some increasing chain from the empty set to all coordinates has a nonsingular principal submatrix at each step. The terminal S is included because publication follows the final write as a distinct event. Certifying one proposed order requires only checking its successive principal submatrices. This condition says nothing about whether a caller can observe a phase, or progress while a qualified sample is delayed.

For any subset S, old coordinates outside S are still present directly, so narrower views can stay open even when exact reconstruction of the full x fails. A service can apply the row test separately to each demanded projection. If an additional trusted linear witness Hx survives throughout installation, replace Cₛ by the stack of Cₛ and H. Passing this test gives the current read at that cut. A witness established only after the destructive write cannot use an old distinction already lost at that write.

## One cycle separates buffering from atomicity

Let T rotate a cycle of n≥2 coordinates. A principal submatrix is nonsingular only if its subset is closed under the underlying permutation. Otherwise the row of an index in the subset that points outside has no nonzero entry in the submatrix. A nonempty closed subset of one cycle is the whole cycle. Thus no proper nonempty intermediate set S retains the full old view, even though both the initial and completely transformed images do. If writes are restricted to putting cells directly in their final state, a zero-buffer construction preserving the old whole read needs a batch containing the entire cycle. This conclusion does not apply to staging encodings other than final rows, or to observers whose projection passes the smaller test.

One extra scalar meets the full-read contract with individual writes. For y=(x₂,x₃,…,xₙ,x₁), retain x₁ first. Write the coordinates from 1 through n in order, using the still unchanged next coordinate or the retained scalar as the source. At any proper nonempty prefix ending at j, the replaced coordinates contain x₂ through xⱼ₊₁, and the untouched tail contains xⱼ₊₁ through xₙ. Together with the scalar every old coordinate is readable. The final rotation already contains all coordinates and the old view is its inverse until publication. In any proper prefix the raw values alone omit x₁, so at least |F| distinguishable witness values are necessary there. The scalar is sufficient and meets that single-cut lower bound. Disjoint cycles can reuse it sequentially if the phase and buffer binding prevent observing the new buffer as evidence for the old cycle. Other already-finished cycles are inverted directly before publication.

**Disposition.** In this read model an immutable full predecessor, coordinated multi-cell updates, selective pause and phase-qualified decoding provide different ways to cover the destructive interval. The candidate can justify the choice against the actual observer projection. Costs of coherent sampling, trusted phase association and observation latency remain with the realization.

**Basis and cheapest falsifier.** The rank and cycle arguments are hand derivations. Two-coordinate swap is the smallest negative control. Force the same first written value in two old images that differ at the overwritten coordinate, then read before publication. Their qualified snapshots agree while their required old views differ. The positive control preserves that coordinate in the buffer with the same phase binding. An actual installation must also account for partially visible writes, recovery of the phase and independently consuming effect paths. No execution or installation mechanism was qualified here.
