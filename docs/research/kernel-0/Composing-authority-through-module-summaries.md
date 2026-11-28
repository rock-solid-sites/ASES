---
title: Can separate policy owners verify grounded authority through a shared interface?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Grounding-delegated-authority.md
  - docs/research/kernel-0/Grounding-modular-assurance-after-recovery.md
  - docs/research/kernel-0/Combining-proofs-that-spend-authority.md
last_updated: 2026-11-29
---

# Can separate policy owners verify grounded authority through a shared interface?

A Work Unit can have several authorities with private policy state and a small set of shared claims. Grounded authorization need not put all their rule tables in one trusted processor. An exact interface summary can replace each private derivation for this calculation, provided the shared resolver establishes a **least** fixed point at the same policy cut. [Grounded derivability](Grounding-delegated-authority.md)

## Composition theorem

Fix a coherent version of each module's finite positive rules and local roots. Its scope is the shared atoms P and its own private atoms; no module reads another's private atoms directly. A module may derive new shared atoms. Every authoritative root is either a local root of its module or in the set B of independent shared roots. For a set X⊆P of supplied shared seeds, let Cᵢ(X) be the full least local closure using X and module i's own roots. Write fᵢ(X)=Cᵢ(X)∩P for its exposed answers. These summaries are monotone and include their seeds. They need exact behavior on all seed sets the resolver may use, which can include intermediate partial sets rather than only final consistent worlds.

Start from B and repeatedly add all fᵢ(X) until stable. The result X* is the least shared fixed point above B. With finite P there are at most |P| strict addition rounds, independent of the number of private atoms. Reconstruct module i's private portion using Cᵢ(X*). This yields the exact global least closure.

For the first inclusion, every globally closed state with shared portion X contains the local closure Cᵢ(X). Its private data supply one closed extension of those seeds and local roots. Hence X is closed under every fᵢ, and it contains X*. For the reverse inclusion, at X* every local closure has shared portion exactly X*. Join X* and each of its private portions. Every rule is within a single module and is therefore satisfied in that union. The join contains all the roots. The global least closure is no larger than that join. Finally, the private least-closure property shows each private portion is contained in every globally closed state above B, since all such states contain X*. The two inclusions establish equality. The [Lean proof](proofs/ModularAuthority.lean) checks this decomposition from a least-local-closure contract.

## Evidence to preserve at a module boundary

- A returned claim can depend on supplied seeds. The caller should be able to tell which claims were used, either through the full summary or a checked supporting proof. Treating the returned claim as an independent root changes the equations.
- Each summary must bind the actual module, rule revision, roots and public vocabulary. An authentic reply for a previous snapshot can justify a historical assertion and fail as a current admission premise.
- After withdrawal, iteration from the old shared cache can stop at a larger fixed point. For example module A exports a from b, module B exports b from a, and the original external seed a has disappeared. Both module equations accept {a,b}, but the least grounded result is empty. An incremental reset can apply the earlier affected-cone theorem when exact changed roots, rule heads and relevant dependency edges are known. Binding several owners' revisions to the authority decision remains a separate obligation.
- Explicitly listing all minimal supports can be expensive. A rule allowing any k of n shared inputs has binomial(n,k) minimal supports, even though a count suffices to compute the summary. The theorem does not require publishing those supports in full, disclosing private policy to arbitrary observers, or adding an authoritative global store.

This composition concerns reusable positive claims. If crossing the interface consumes a token, independent invocations of the same summary cannot also prove disjoint use of that token. A typed consumption check or another resource bound must be applied at the actual effect. [Consumable authorization](Combining-proofs-that-spend-authority.md)

**Disposition.** A proposed authority decomposition can be tested with a two-module unsupported cycle and a positive control with one independent live root. Exact module summaries and grounding are separate from authentic coherent observation and conservation. No module API or runtime experiment was adopted or run.

## Mechanized obligations

Run `lean docs/research/kernel-0/proofs/ModularAuthority.lean` with Lean 4.19.0. The file verifies that a globally closed state yields a closed interface, that a closed interface lifts to the local closures, and that leastness lifts. The proof assumes complete local closures. It does not establish native correspondence or compiler extraction.
