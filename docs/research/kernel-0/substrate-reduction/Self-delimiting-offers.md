---
title: How much framing does a protected offer need?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Event-driven-boundary.md
  - docs/research/kernel-0/substrate-reduction/Specializing-the-transition-law.md
last_updated: 2026-11-29
---

# How much framing does a protected offer need?

A fixed lane can convey a complete offer without a separate ready field in a monotone data phase. For arbitrary arrival order, the legal asserted-wire sets must be an antichain. Applying the exact wire bound for that model to the bounded catalog gives 35 data rails over five protected lanes. The result removes an independent field that can arrive ahead of the data. It still requires a phase contract, data-dependent completion and protected origin.

## Prior art and scope

Classical delay-insensitive coding derives the antichain condition. The prior Kernel-0 ingress result used a fixed wire lane plus an 11-bit payload and valid signal, sampled together under synchronous timing. The event construction separates completed offers from their transport and identifies the need for complete same-phase evidence. The route here reuses the old coding theorem and applies it to the exact bounded offer alphabet, including its requirements for positive and negative replies. [Verhoeff, *Delay-insensitive codes*](https://doi.org/10.1007/BF01788562) · [Fixed ingress](https://github.com/rock-solid-sites/ASES/blob/ac9d128e984dddecbbf08c810a9cfc53e9754ac9/docs/research/kernel-0/Kernel-0-Ingress-Reduction.md#boundary-and-stopping-rule) · [Event-driven boundary](Event-driven-boundary.md)

In one explicitly delimited local data phase, let n independently delayed Boolean rails start at zero. A legal offer is a fixed nonempty set S of rails to assert exactly once in the phase. Any subset of S may have arrived at an observation, and every asserted rail may be delayed arbitrarily. The receiver needs to correctly recognize every fully delivered offer, even if the sender stays quiet afterward. Start with the fault-free phase grammar. The availability statement is conditional on delivery, separate from the ability of the receiver to proceed.

## Necessity and construction

Suppose the legitimate symbols A and B have asserted sets A⊂B. Fully deliver A in one history. In another, deliver the same rails in the same order for B and delay the remaining ones. At any finite local decision in the first history the second can still look identical. A receiver required to recognize A there is wrong in the second, even if it keeps earlier observations of the delivery order. Pacing, tolerance of long delays and exact use of the same observable completion logic are essential to this lower bound.

Conversely, assign distinct legal symbols sets such that no coded set contains another. Resolve a symbol when the received set equals its codeword. No proper prefix of a different legal transmission can trigger that recognition. A constant-weight code provides the simplest construction. A receiver may use a fixed per-code conjunction of arriving rails and no sender-chosen ready bit. If the grammar permits noncodeword weight-k patterns, weight alone does not select a case. The actual recognition and the exact occurrence it witnesses must still be bound to the effect boundary.

For a uniform random ordering of n rails, take the chain of successively larger prefixes. A set S of size k appears in the chain with probability 1/binom(n,k). A chain includes at most one member of any antichain. Taking expected occupancy gives the Lubell–Yamamoto–Meshalkin bound

```text
sum over codewords S of 1 / binom(n, |S|) ≤ 1.
```

Hence at most binom(n,⌊n/2⌋) symbols fit. All middle-weight subsets attain that size, so the bound is sharp. It is a minimum rail count only in the given independent binary, monotone per-phase signaling model without another completion observation. With one symbol and no external start indication, use at least one asserted rail to separate an actual offer from idle. [Standard counting argument, MIT combinatorics notes](https://ocw.mit.edu/courses/18-226-probabilistic-methods-in-combinatorics-fall-2022/mit18_226_f22_lec01-02.pdf)

## Applying the result to the pinned catalog

The manager transmits one establish, 28 grants, 32 restrictions and six replacements. Each left lane has the common 15 worker templates plus seven delegation templates. The right lane has just the common 15. The common set counts four setters, two flips, two content accepts, two resumes, four pair values and one mixed proposal. This keeps denied catalog symbols in the alphabet where the observer requires their attributed replies.

| Protected origin | Exact catalog symbols per lane | Minimum rails per lane |
| --- | ---: | ---: |
| Management | 67 | 8 |
| a0, a1 or a2 | 22 | 7 each |
| a3 | 15 | 6 |

The total is 35 rails for five independent phase-coded data paths. For comparison, preserving 2,048 distinct payload values on one monotone lane needs 14 rails, since the largest 13-rail code contains 1,716 values. The curated alphabet is a narrower interface than raw 11-bit words. The 35 excludes reset/phase acknowledgments, outputs and effect-side selection. The synchronous design counted 60 ingress wires including valid bits. The comparison isolates a representation count under different timing models, not area, latency, or complete wiring cost. No synthesized comparison or physical test was run.

## Residual trust and the invalid-word obstruction

Completion by code recognition is safe only for the stated monotone grammar. If a malformed transmitted terminal set may strictly contain a valid codeword, that prefix can arrive identically to the fully delivered valid offer. A requirement to reject *every such terminal word before making any effect* contradicts the same liveness premise. If a malformed subset can be a prefix of a legal offer, arbitrary silence also cannot supply a definitive finite denial while allowing the delayed valid offer. To promise both, supply trustworthy terminality, restrict what waveforms a source can produce, or define the locally recognized symbol itself as the submitted event and specify late activity separately. A static lane can bound the source identity while leaving waveform grammar completely unenforced.

Repetition has a separate boundary. Before another data phase the receiver must learn that the previous phase is closed and stale assertions cannot be included. Seeing all-zero once does not settle the issue if a late event from an old phase may still surface. Phase custody can come from acknowledged reset, intrinsically single-use paths or another enforceable causal contract. Interacting effects continue to need current-state ordering, and a rail protocol supplies no physical non-confusability or durability evidence by itself.

[SelfDelimitingCapture.lean](proofs/SelfDelimitingCapture.lean) proves exact decoding iff proper-prefix conflicts are absent, the malformed-superset obstruction, and the rail arithmetic. The known antichain size theorem is used with its proof above. There is no new circuit or simulation evidence. The cheapest prospective physical discriminator adds delayed rails, stale data across a reset phase and a malformed superset to the previously recorded whole-capture case. It requires admission before execution.
