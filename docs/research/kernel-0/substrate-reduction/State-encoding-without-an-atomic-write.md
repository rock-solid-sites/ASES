---
title: Can state encoding itself rule out a torn publication?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Timing-obligations.md
  - docs/research/kernel-0/substrate-reduction/Publication-without-pausing-readers.md
  - docs/research/kernel-0/substrate-reduction/Retained-information-in-the-bounded-model.md
last_updated: 2026-11-29
---

# Can state encoding itself rule out a torn publication?

An encoding can make every partial result of an allowed update visibly unavailable. For a read spanning at most one update, independently gathered cells can then decode only a state actually present during that read. This removes the need for a separate reader pause or version tag in that scoped model. It trades the mechanism for additional code space and a weaker availability requirement. It does not give safe multi-install reads.

## Exact condition for a single install

The direct ingress research showed a valid but wrong intermediate state, (1,0), while publishing the complete (0,0) to (1,1) effect. The [earlier local publication construction](Event-driven-boundary.md) hides intermediate cells, and the [pinless snapshot result](Publication-without-pausing-readers.md) uses immutable naming or validation. This investigation keeps one mutable image and asks when its encoding alone can distinguish a legal endpoint from a valid-looking torn word.

Assign every authoritative image an injective codeword. An allowed update changes one old codeword a to a new codeword b. Each differing cell switches at most once from its old value to its new value. Different cells can switch in any order. An observer may assemble one read from different cell observation times, and its read overlaps at most one install. The decoder reports unavailable for noncodewords. No reader triggers a protected effect except under its own current-use condition.

The exact condition is

```text
for each allowed install a -> b:
  every codeword whose cells all agree with a or b is a or b.
```

The two endpoint qualifiers are separate. Necessity follows by delivering first precisely the changed cells that make a third codeword. A read at that intermediate cut produces a forbidden publication, even though every cell behaved faithfully. For sufficiency the collected word is always a cellwise mixture of the old and new. By the condition any returned codeword must be an endpoint. If the reader collected the entire old code, it must have read the first changed cell before that cell changed. The old image was still present at the start of the read. If it collected the entire new code, it must have read the last changed cell after that change, so the new image was present by the end. In the stutter case there is only one endpoint. This gives a whole snapshot for an accepted read under this one-install envelope. It does not allow an old result to authorize a later protected effect.

## Constructions and lower bound

A one-hot code has one cell for each image. Along an update from a to b no other image's cell can be high. The decoder can return the corresponding image when exactly one cell is high, and unavailable when zero or more than one cell is high. This can realize the whole-read contract with neither a version comparison nor a separate busy cell. The decoder and all cell transitions still require a faithful observation boundary. Depending on the allowed transition graph, a compact encoding can work when every actual edge changes only one cell. An edge in the ordinary compact binary word is insufficient when several independently movable fields can form another allowed endpoint elsewhere in the graph.

With arbitrary updates between every pair of codewords, this is the binary two-frameproof property. Partition n cells into two halves. Each codeword must be unique on at least one half. Otherwise choose a different codeword that agrees on the first half and another that agrees on the second. Their cellwise mixture gives the original codeword as a forbidden third value. Consequently the total number K of holdable values satisfies

```text
K ≤ 2^floor(n/2) + 2^ceil(n/2).
```

For 8,442, 6,332 and 1,914 images this simple bound requires at least 25, 24 and 20 cells respectively **if every pair may be written in one install**. These are lower bounds for an additional arbitrary-image writer claim. The bounded source allows only catalog transitions, so those numerical lower bounds cannot be assigned to that circuit. Its actual sparse-edge encoding may use fewer. This comparison shows the potential cost of trading a protected publication mechanism for a code when transitions are unconstrained. [Blackburn, *Frameproof Codes*](https://doi.org/10.1137/S0895480101384633)

Constant-weight monotone capture codes are not automatically suitable for this state update. For instance weight-two codewords 0011 and 1100 can pass through 0101, also weight two, under independent cell switching. Antichain capture forbids premature assertion within a one-way monotone rise. In-place state updates can both drop and raise cells, which permits this different mixture.

## Tight result for the bounded work pair

The work pair alone can use three cells x, y and x⊕y. Every distinct pair of valid even-parity codewords differs at exactly two cells. Switching just one of those two produces odd parity, which the decoder can treat as unavailable. All four work states of the independent and exclusive profiles fit. The coupled profile uses three of them and retains its ordinary guard. Because a fully privileged lane can issue any legal pair from any old pair in these profiles, the all-pairs condition applies to this slice of the catalog.

Two cells cannot encode even the three coupled work states under the declared update envelope. Every three-element subset of the four two-bit words contains a complementary pair. Each cell differs between the complementary endpoints, so their mixture can reproduce the third valid word. Three is therefore the exact minimum for all three bounded pair policies under independent single-install switching. The transition law retains exact pair semantics. The extra cell replaces a full-image write premise for the pair only and costs a check at its observer. Whether it removes an actual mechanism depends on how the reader's one-install envelope and parity observation are enforced.

The parity construction extends to any binary image with at most two raw cells changed per permitted transition. Adding overall parity makes every distinct installed edge have Hamming distance two. More generally, if valid codewords have minimum distance d and the allowed endpoints are closer than 2d, no third codeword can be a cellwise mixture. The distances from an intermediate mixture to the endpoints sum to the distance between the endpoints. A third codeword would need at least d to each. This condition can certify sparse update families without assuming all image pairs are installable. The full Kernel-0 rights picture still needs its own move support and observer proof.

## A multi-install counterexample

Even one-hot coding cannot generally remove reuse validation over arbitrarily long reads. Let A=100, B=010 and C=001. A reader samples the B cell as zero while A is current. Install B and then let the reader sample the A cell as zero. Begin installing C. Raise the C cell before lowering the B cell, and let the reader sample C as one and finish before B falls. The returned code is 001, even though C was never a complete image during the read. Both individual installations satisfy the one-hot single-update condition. Selecting a code that rejects a third mixture in each update does not prove that separately sampled cells reach a single published cut over multiple installations.

[StateEncoding.lean](proofs/StateEncoding.lean) checks one-hot separation, the half-partition mixture witness, the endpoint-at-start/end proofs, and the finite arithmetic, and the exact pair parity and two-bit obstruction. No state encoding was built or costed. The precise alternatives are fewer reader-side mechanisms with a one-update read envelope and larger codes, or an independently justified selection and observation discipline under longer overlaps.
