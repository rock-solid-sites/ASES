---
title: Write order and evidence for configured swaps
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Reading-through-an-in-place-transform.md
  - docs/research/kernel-0/substrate-reduction/Recovery-evidence-before-an-in-place-install.md
last_updated: 2026-12-01
---

# Write order and evidence for configured swaps

The optimum retained witness for a fixed schedule of disjoint swaps is the largest number of pairs opened at once. Even a frozen witness meets that bound. A write order selected from stable configuration can need one witness cell where a single write order required to support all configurations needs half the data cells. [Linear transforms and frozen witnesses](Reading-through-an-in-place-transform.md)

## A configured reversible operation

Fix 2m data cells over a finite field, with m≥1. A protected stable header specifies a perfect matching of the cell indices. The new image swaps the two old field values within each pair and preserves that header. The whole transform is reversible. Before the protected publication cut, readers must still get the full old image. An installer writes each cell directly to its final value once. A reader coherently observes the actual image, declared phase, trusted header and any witness. This is the qualified current-read model of the linear transform report. It does not infer a coherent sample from independent raw reads.

First fix the matching and the order of individual writes. A pair is open at a phase if its first cell has been written and its second has yet to be written. The two raw cells of an open pair both contain the second cell's old value. The old value of the first cell is absent. In every closed pair both original values remain readable, whether neither or both writes have occurred.

## Exact witness size for a schedule

Let b be the largest number of open pairs at any phase. At a phase attaining b, fixing every available old field leaves b missing fields independently variable while the entire raw image and phase stay fixed. Exact reads therefore require at least |F|ᵇ distinct witness values. An adaptive buffer can meet the bound by storing one field per open pair and releasing it after the pair closes.

A fixed witness of b fields also suffices. Regard each pair's open phases as one interval. Assign each pair a color when it opens, reusing colors of ended intervals. At most b−1 other pairs are open at that point, so b colors suffice and simultaneously open pairs have distinct colors. Before the install, record for each color the field sum of the first-written old coordinates of all pairs assigned that color. At any read phase, all of its summands but at most one are available in raw cells with known meanings. Subtract the readable summands to recover the remaining one. Repeating the decoding for each color reconstructs the full old view. The schedule and header supply the interpretation of the sums. The witness alphabet of size |F|ᵇ thus attains the bound without a phase-dependent rewrite of witness data.

## When the order is fixed across configurations

If the installer chooses its order from the trusted matching, it can write each pair consecutively. Then b=1 for every matching. This meets the uniform one-field bound for the profile. The chosen order by itself carries no extra old-data information, since it depends only on the visible matching.

If one common order must work for every matching, consider its prefix of m writes. There is a legal matching pairing each member of that prefix with a member of its complement. All m pairs are then open. Even a decoder knowing the matching and a witness computed specially for it needs m field values' worth of evidence in that configuration. No phase can have more than m open pairs. The fixed-schedule construction attains this worst case.

More precisely, b=1 for a given order and matching iff the matching pairs are consecutive in that order. When a first cell is written, choosing any different pair's first cell next would make two pairs open. The only possible next write is its partner. Induction identifies the whole matching from consecutive pairs of the order. Consequently a repertoire of literal orders that guarantees one-field evidence over all matchings needs at least `(2m−1)(2m−3)…1` orders. This is the number of perfect matchings, and one chosen order per matching is sufficient. A configured algorithm can generate the needed order from the protected header without storing that many plans. The lower bound concerns the number of possible schedules that the implementation must admit under the one-field promise.

**Disposition.** A minimum content-witness claim for a publication mechanism depends on which write orders its configuration actually permits. Fixed write order, scheduled consecutive support, and buffering give different requirements even with one reversible update family and the same observer interface. Preparation and retention of the matching header, sampling coherence and recovery after partial writes remain separate.

**Basis and cheapest falsifier.** These are hand deductions for disjoint swaps, direct final-cell writes and a bound pre-publication sample. Fix a data-independent order, pair its first half with its second half, and stop at the midpoint with the same later fields but distinct earlier fields. For a positive control process the same matching pair by pair and verify that a single frozen color sum recovers the temporarily missing field. No write schedule checker or native experiment was run.
