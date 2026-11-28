---
title: Which cancellation outcomes can recovery infer from a closed epoch?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Recoverable-owner-selection.md
  - docs/research/kernel-0/Custody-at-an-admission-closed-cut.md
  - docs/research/kernel-0/Receipt-retention-after-replacement.md
last_updated: 2026-11-28
---

# Which cancellation outcomes can recovery infer from a closed epoch?

Closing an execution's effect paths can settle what every old request is still allowed to do. It does not establish which eventless requests the owner once selected. A recovery contract can save precisely that historical information by choosing a response which never asserts old selection. This distinction extends the eventless native reservation argument from one request to a whole scoped namespace. [Selection and cancellation alternatives](Recoverable-owner-selection.md)

## A closed-epoch response rule

Fix one authenticated Work Unit, attachment, execution epoch and request namespace. An authorized retirement binds the entire namespace to a protected closure cut. All relevant effect paths serialize acceptance with their own closures. Local closure can occur at different times, provided their outcomes stay closed and the final acceptance map is complete for all paths, including effects accepted before their closures. Each accepted key binds its exact payload and prior response. Assume there are no separate unresolved obligations for eventless reservations. The map and the closure survive the declared fault, or are reconstructed with equivalent evidence. A key cannot confer authority in a different epoch.

Two retry contracts then differ on one predicate.

| Request observation | Exact selected-attempt history | Uniform terminal response for a retired namespace |
| --- | --- | --- |
| Accepted before closure, with an exact matching payload | Replay the retained acceptance | Replay the retained acceptance |
| Absent from the final acceptance map, formerly issued | Report cancelled by retirement | Report closed, with no accepted effect |
| Absent from the final acceptance map, never issued | Report unused | Report closed, with no accepted effect |

The uniform response is a fact about this retired namespace and the complete absence of an accepted effect. It makes no assertion that an individual cancellation happened. A mismatched payload on an accepted key retains the same conflict rule in both contracts. A direct operation that previously received a distinct reply, or issued an independent promise, can require a richer historical contract. Tagging old keys only at a caller is insufficient if the effect boundary can confuse the old and new epochs. [Bound final extent](Custody-at-an-admission-closed-cut.md) · [Delayed admission and reuse](Tenure-reuse-and-delayed-admission.md)

**Exact emission bound.** Keep the accepted map, all ordinary application state and all query inputs fixed. Suppose n distinct eventless keys could have been selected, with every subset reachable. The exact history contract has 2ⁿ distinct answer vectors on these fixed inputs. If two different subsets yield the same surviving evidence, take a key in their symmetric difference. Its unused and cancelled replies must disagree. Hence the combined surviving evidence must distinguish every reachable selected subset, giving an n-bit fixed-length lower bound for this family. If the native interface allows at most one unresolved reservation, this family is narrower. With n admissible possibilities and the empty subset, only n+1 different negative-side profiles are needed. A trusted proof of issuance supplied on query can carry part of this information, provided its scope and entitlement match the observer's promise.

**Elimination.** With the uniform contract, every candidate key absent from the final acceptance map yields the same scoped answer. The whole selected subset can be omitted once the retirement cut is protected and all other obligations resolve independently. This is different from a consumer giving up its ability to recover old accepted receipts. It can keep exact replay for every accepted key while eliminating eventless-selection history. An old retry must never create a new effect in this closed namespace. If any actual path survives closure, absence at a read is only a provisional observation. [Receipt retention and explicit release](Receipt-retention-after-replacement.md)

## Where the terminal decision belongs

For an individually open attempt, the abstract effect record can have a single authoritative transition from pending to accepted or from pending to cancelled. Once either is reached, every later decision observes the recorded terminal state. This construction requires that the first choice excludes the other **at the effective boundary**, independently of when F3 displays its materialized status. A race which appends externally and only then contests a source-local cancellation register can allow a visible effect plus a terminal cancellation. Resolving that race at the actual effect boundary, or using a checked fence and complete final evidence before cancellation, is a separate refinement obligation.

In the pinned native evidence, the outer reply can still know an F4 historical outcome while F3 is unresolved. The eventless case is an unresolved owner obligation under the pinned source. Under a proposed uniform retirement contract, the cheap source-level discriminator is the actual entitlement of anyone receiving the reservation status. If it must establish a prior issuance for the old key, an epoch-closed answer alone is too weak. If it promises only stable absence of an effect and prospective closure, select-or-stage distinctions can be eliminated after a correct retirement. Neither proves closure for a gate that still holds an old permit, nor answers whether a retained published event is valid without its bound evidence. [Native settlement boundary](Native-acceptance-and-recovery-boundaries.md)

**Disposition.** Specify which of the two negative answers survives retirement before choosing a representation. A future native comparison needs a separate admission. It must hold the closed final acceptance map fixed and vary whether the eventless key had been selected. Include a positive exact replay and a delayed old request after closure. If the closure premise cannot be represented at the native owner, continue on the deductive contract branch.

## Mechanized obligations

The [Lean proof](proofs/ClosedEpochOutcomes.lean) verifies the negative-side indistinguishability result, the uniform quotient, and terminal stability for an atomic disposition relation. Run `lean docs/research/kernel-0/proofs/ClosedEpochOutcomes.lean` on Lean 4.19.0. All three lemmas checked with standard Lean axioms. The proof does not attest finality or atomicity of the physical effect.
