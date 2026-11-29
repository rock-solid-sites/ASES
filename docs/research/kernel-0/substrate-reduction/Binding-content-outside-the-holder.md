---
title: How much trusted information binds outsourced content?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Kernel-0-Evidence-Packet.md
  - docs/research/kernel-0/substrate-reduction/Retained-information-in-the-bounded-model.md
  - docs/research/kernel-0/substrate-reduction/Publication-without-pausing-readers.md
last_updated: 2026-11-29
---

# How much trusted information binds outsourced content?

The execution holder does not have to store all accepted bytes. It must still distinguish which contents it accepted whenever the external provider can substitute alternatives and the consumer needs exact recognition. In that fault model a fixed-size digest and an arbitrarily large untrusted proof cannot by themselves supply unconditional exact equality over an unbounded alphabet.

## Binding and retention have different effects

The [provisional semantics](https://github.com/rock-solid-sites/ASES/blob/00086d1722a22b481daa834b1e2b0f1a2d3e2b9e/docs/research/kernel-0/Kernel-0-Abstract-Semantics.md#parameters-and-meaning) distinguishes authoritative meaning from external candidate material. [Re-minimization](https://github.com/rock-solid-sites/ASES/blob/741abfb905a270a90cab62213cf74fcda257b223/docs/research/kernel-0/Kernel-0-Re-Minimization.md#removal-audit) already establishes that saying a digest survived does not demonstrate recoverable content. The direct RTL's content bit is complete because its declared alphabet has only two values. The question here is which part of the integrity obligation moves or remains when a more general substrate stores only an authenticated selector.

Let H(c) be all the retained trusted information that differs with accepted content c at the observation boundary. The provider supplies a candidate byte value and any evidence. Require a positive verification path for every genuine accepted value and forbid any evidence that verifies different content when the trusted state is still H(c). Provider-supplied evidence can be arbitrary in this model. Availability means complete authenticated content can actually be delivered for the required trace. It is a separate promise.

If distinct accepted contents a and b have H(a)=H(b), take a candidate and evidence that correctly succeed for b. The same candidate and evidence can be supplied while a is selected. The checker sees the same full tuple, so it also accepts b there. No length of untrusted proof fixes that collision. The result holds even when a verifier can distinguish schemas, check proof syntax or account for outer process identities. Any extra authenticated evidence that truly differs between the two states belongs in H.

For B arbitrary content bits, at least B bits of trustworthy distinguishability are necessary in this unconstrained substitution model. A semantics that treats different bytes as interchangeable counts the equivalence classes the consumer actually requires. Computational collision resistance or unforgeability changes which adversarial histories can occur and may permit useful smaller commitments. It supplies a conditional rather than information-theoretic exactness claim. This argument neither disproves that conditional assurance nor selects a cryptographic mechanism.

## Trusted structure can shrink the candidate family

Suppose the gate also observes an authenticated static context z, such as an immutable enclosing object that fixes part of the content. Only the agreed set S(z) is possible in that context, and the checker can test membership. A code chosen with that context can use as few distinguishable labels as the largest S(z), by assigning distinct labels within each context. The context's information and correctness are part of the retained boundary. A small label inside one trusted slot does not imply small total retained trusted information.

A single reusable label function of contents alone can require more. Join two distinct values by an edge if some S(z) contains both. Vertices connected by an edge need different labels, since otherwise one positive verification supplies a false acceptance for the other. Conversely a proper coloring suffices, since the reader can test context membership and equality of the label. Thus the exact vocabulary is the chromatic number of this conflict graph for a static encoder. For three values with contexts {a,b}, {b,c} and {c,a}, every context has just two alternatives. Every pair conflicts somewhere, so a context-independent one-bit code fails. Per-context coding can use one bit only because the writer and reader have the same authenticated context. If the context itself changes after encoding, a separate proof of migration or stability is needed.

Another structural choice is a protected immutable reference. If no actor or fault in the claim can substitute a different value at that reference, the impossible candidate cases need no runtime hash comparison. The assurance follows from the immutable binding and storage path instead. A mutable mapping hidden behind a stable-looking address does not satisfy the premise. Losing the object remains distinct from any attempted substitution. If consumers require exact data after executor loss, the full content must still be retained or reconstructible outside the lost component.

[ContentBinding.lean](proofs/ContentBinding.lean) proves the certificate-collision obstruction and the exact static-label criterion with authenticated side context. These are boundary reductions for content integrity and retrieval. They do not assert a storage implementation, a physical failure model, or any Work Unit recovery procedure.
