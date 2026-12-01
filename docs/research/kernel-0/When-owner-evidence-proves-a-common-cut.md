---
title: When owner evidence proves a common cut
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Composing-a-continuing-owner-with-separate-effects.md
  - docs/research/kernel-0/Finding-a-common-lease-window.md
  - docs/research/kernel-0/Checking-coherent-cuts-across-independent-positions.md
related_documents:
  - docs/research/kernel-0/substrate-reduction/Minimum-observer-pause-for-a-split-publication.md
last_updated: 2026-12-01
---

# When owner evidence proves a common cut

Matching receipt bindings can establish that several effects occurred without establishing that their live authorizations ever overlapped. In a causal event model, there are separate exact tests for a possible common cut, guaranteed overlap, and validity at a particular protected acceptance. A terminal historical fact has no expiry edge in this model, which explains when independent receipt collection is sufficient.

## Decision and model

The [separate-effect refinement](Composing-a-continuing-owner-with-separate-effects.md) joins historical terminal receipts for one accepted obligation without simultaneous owner sampling. It does not justify joining volatile authority or currentness. The earlier [lease comparison](Finding-a-common-lease-window.md) distinguishes a real overlap from one usable committing timestamp under clock evidence. Fix instead a pure event-order model with no trustworthy clock.

A tuple of facts is required at some logical cut. Every fact already refers to the right subject, scope and effect binding. Each has one establishment event b and, if volatile, one invalidation event d. It is true at cuts after b and before d. Terminal historical facts have no d. Use a known finite partial order P containing these events and all trusted constraints on the compared history. Assume every linear extension is a feasible timeline for this abstraction. Events at different endpoints are distinct here. If a trusted operation establishes and invalidates facts in one atomic step, its modeled cut semantics must specify the corresponding inclusive or strict boundaries.

## Three exact questions

**Possible overlap.** Some history compatible with P contains a common cut if and only if no invalidation is known to precede any required establishment. Insert a marker c for the proposed cut, with each b before c and c before every d. A cycle through c exists precisely when P contains a path from some d to some b. If there is no such path, topologically sort the augmented graph. This gives a legal witness with all facts true at c. It does not say that the real history contained that cut.

**Guaranteed overlap.** Every history compatible with P contains some common cut if and only if P forces each required establishment before every invalidation. When all those comparisons are forced, put the cut after the last b and before the first d in the actual timeline. If one comparison b before d is missing, either d is already known to precede b, or adding d before b is consistent with P. A linear extension realizing that order contains no cut with both requirements true. This is an indistinguishability witness against a guaranteed claim.

**Validity at the actual acceptance.** If a protected publication or authorization occurs at an existing event c, every compatible history has all the facts live there exactly when P forces each b before c and c before every d. The previous guaranteed-overlap test does not imply this. A common interval could end before a later unguarded use. Each missing edge has a compatible order moving the corresponding lifetime boundary to the wrong side of c. Requiring the common cut before a response can be modeled by adding that response as another upper boundary. When there are no volatile facts, their joint historical truth follows after their actual establishment and before the claimed result only if those establishment events precede that result.

These are three different questions on the same evidence. If an installer's order language excludes some linear extensions for other reasons, sufficient forced edges remain sound, but a missing edge no longer gives a necessary failure unless its reversed order is itself feasible.

## Receipts and the protected consequence

Two local receipts can be fully authentic and individually current when issued, yet one can expire before the other becomes live. If evidence contains only each issuer's local sequence, the two receipts can correspond either to overlap or to disjoint intervals. Matching request identity excludes cross-request substitution and does not create a missing order edge. An actual protected hold through a shared acceptance contributes the upper-bound edges. Genuine causal delivery of the new evidence to that acceptance can contribute the lower-bound edges. Neither is supplied by a promise that a producer will normally be fast.

By contrast, retained historical results of independent parts have permanent meanings under the replay contract. Completion may collect them in any order and report that every part has occurred once their matching evidence is available at its real receiver. It still must not claim that each owner's current value remains at that effect's postcondition. If the required result includes both historical and live facts, only the live facts impose upper endpoints, and every required fact still contributes a lower endpoint.

**Cheapest falsifier.** Withhold one missing required order relation. Reverse it in a compatible history, either expiring one owner before another becomes ready or placing a particular expiry before the actual acceptance. Keep all local receipt bindings unchanged. The positive control uses phase-owned holds or historically terminal facts to establish all the required edges and then an actual progressing acceptance.

**Assurance.** The three criteria are hand deductions for exact causal evidence and interval-shaped fact lifetimes. They do not construct the effect-side holds, prove complete event capture, handle repeated intervals under the same witness identity, or establish availability across stalled owners. No experiment or proof execution ran.
