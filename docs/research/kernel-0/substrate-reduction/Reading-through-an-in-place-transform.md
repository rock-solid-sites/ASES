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

The raw cells of a partial installation can sometimes encode the previous authoritative view even as they acquire their final new values. In a bounded linear model, an exact condition determines which orders preserve that view without retained old bytes. One frozen witness scalar suffices for every invertible transform if the installer chooses the order. For a singular transform, the dimension of its kernel gives the exact number of witness scalars. [Selective pause for exposed raw values](Minimum-observer-pause-for-a-split-publication.md) · [Recovery evidence for interrupted installations](Recovery-evidence-before-an-in-place-install.md)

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

## Process directed cycles using one reusable scalar

Start a block after installing a set S whose principal submatrix is invertible. Include the initial empty S. Write U for the remaining indices. Remove the known contribution from yₛ in the pending final rows using the Schur complement

`M = T[U,U] − T[U,S] T[S,S]⁻¹ T[S,U]`.

For any pending row i, its adjusted value after replacement is `yᵢ − T[i,S] T[S,S]⁻¹ yₛ = M[i,U] xᵤ`. Build the directed graph with edge i→j for every nonzero entry Mᵢⱼ. If it has a cycle, choose a shortest one B, allowing a diagonal entry as a cycle of length one. The cycle vertices have no additional edges to each other. An edge skipping the designated successor would close a strictly shorter cycle using part of the chosen one. Thus M[B,B] is a cyclic permutation with nonzero row weights.

The raw values for U outside B are still their old coordinates throughout this block. In each written row of B, subtract their contribution and the known contribution of yₛ. After dividing by its nonzero weight, the adjusted written row gives the old coordinate of its successor in B. Every as-yet unwritten row of B gives its own old coordinate. Before starting the block, put the first old coordinate of a nonsingleton cycle in the scalar, then write along the cycle as above. These data recover all xᵤ, which in turn recover xₛ from yₛ. A singleton pivot needs no scalar. The writer can compute its next final row from the same evidence if the original input is no longer held by an Execution.

At block completion the cycle submatrix is invertible. Eliminating the old S block shows that the principal matrix on S∪B is invertible as well. The raw image at this cut recovers all x again, so a later block can reuse the scalar. Each block installs at least one new cell. For invertible T, the Schur complement on nonempty U remains invertible at every step. Its determinant has a nonzero permutation term, so some cycle always exists. Induction reaches the complete new image while retaining the whole old view at every qualified pre-publication sample. The order can be chosen from the transform coefficients in advance.

## Complete the acyclic remainder with exactly the lost information

Let T be singular and let d be the dimension of its kernel. Apply the cycle steps until the complement's graph is acyclic. Its kernel still has dimension d, since the eliminated principal block was invertible. Because d is positive, the same d witness slots can cover the single scalar used in any preceding cycle. At a cut with no partially installed cycle, write d linear measurements of xᵤ chosen to uniquely determine vectors in the kernel of M. To obtain such a map H, choose a basis for that kernel, assign its basis elements distinct unit vectors in Fᵈ, and extend linearly to all of Fᵁ.

Now write the cells of U in topological order of edges i→j. Let K be the prefix of U already written. Consider a difference zᵤ between two compatible old vectors at this cut. The unwritten raw cells require every component outside K to be zero. The adjusted installed rows require M[K,U]zᵤ=0. Rows outside K have no edge to K by the ordering, so they too give zero on zᵤ. Thus zᵤ lies in the kernel of M. The equal witness values imply Hzᵤ=0, hence zᵤ=0. Known yₛ then determines the remaining old components. The same d measurements suffice for every cut in this tail. This proves sufficiency, including the final read just before publication.

The same final cut gives necessity. The raw image is Tx while the reader still requires x, and each fiber of T has |F|^d old values. Any extra witness needs at least that many distinct values to support exact reads, even outside the linear class. The optimal worst-case content witness alphabet for a fixed singular T in this model therefore has |F|^d values. For invertible T, the principal-submatrix chain decides whether the extra scalar can be eliminated.

## Freeze the same size witness before installation

The construction can also retain a single fixed measurement of x before starting and leave it unchanged. In any nontrivial cycle block, each proper nonempty write prefix can lose only the first cycle coordinate from xᵤ. With yₛ fixed, the corresponding changes to xₛ are fixed linear functions of that coordinate. All these cuts have the same one-dimensional raw ambiguity, generated by a vector v whose first cycle coordinate is 1 and whose support lies in the already installed S together with that coordinate. For different blocks these vectors are linearly independent. In any putative relation the latest block with a nonzero coefficient has a first cycle coordinate absent from every earlier vector.

Let S* be the final set installed by complete cycle blocks. Their ambiguity vectors are supported in S*. The kernel of T intersects that coordinate space only at zero because T[S*,S*] is invertible. Hence the cycle vectors together with any basis of the kernel are independent. For the acyclic tail, each raw ambiguity is already in the kernel of T. Its pending coordinates lie in the kernel of M by the previous argument, and the installed yₛ fixes the eliminated equations. Choose a fixed linear measurement of x that sends each cycle vector to the first unit vector and sends the d kernel basis vectors to independent unit vectors. Extend from these independent inputs to a map on the full image space. It uses d scalars when d≥1 and one scalar when d=0 and there is a nontrivial cycle. The map separates every raw ambiguity at every cut of this order, so the witness can be completely installed before the first destructive write. A previously committed witness can stay frozen through recovery if the phase and recording of actual writes also survive.

The bounds count content-dependent witness storage. A trusted phase or write order that also encodes old content would count toward that evidence. Logical operation state, evaluation workspace and coherent access are separate costs.

## Pay only for distinctions the observer can read

For a projected reader Lx, let r be the dimension of the image of the kernel of T under L. A fiber of T has exactly |F|^r distinct required projected outputs. The final pre-publication cut therefore requires at least |F|^r witness values. Use the same chosen cycle order and acyclic tail. Instead of separating the whole kernel of T, choose a map into Fʳ on that kernel with the same kernel as the restriction of L. Such a map comes from choosing coordinates for the image of that restriction. It recovers exactly the required distinctions at tail cuts. For each earlier cycle vector v, arrange that its witness image is nonzero if Lv is nonzero. The independence argument permits all of these assignments concurrently.

If r is positive, there is at least one witness coordinate for those earlier assignments and r scalars suffice, meeting the final-cut lower bound. If r is zero, one scalar suffices whenever the chosen order has a cycle ambiguity that L sees. For all orders combined, the optimum in this case is zero or one. It is zero exactly when some one-cell installation order passes the projected row-space test at every cut. A projection can be readable from the final image and still need protection during installation. For the two-coordinate swap, the sum of the old coordinates is present in the final image as their sum. Either first write duplicates one coordinate and loses the other, so that sum needs a witness at the intermediate cut.

**Disposition.** In this read model an immutable full predecessor, coordinated multi-cell updates, selective pause and phase-qualified decoding provide different ways to cover the destructive interval. The candidate can justify the choice against the actual observer projection. Costs of coherent sampling, trusted phase association and observation latency remain with the realization.

**Basis and cheapest falsifier.** The rank and cycle arguments are hand derivations. Two-coordinate swap is the smallest negative control. Force the same first written value in two old images that differ at the overwritten coordinate, then read before publication. Their qualified snapshots agree while their required old views differ. The positive control preserves that coordinate in the buffer with the same phase binding. An actual installation must also account for partially visible writes, recovery of the phase and independently consuming effect paths. No execution or installation mechanism was qualified here.
