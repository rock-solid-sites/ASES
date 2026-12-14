---
title: Sharing tenure labels across effect guards
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Tenure-reuse-and-delayed-admission.md
  - docs/research/kernel-0/Independently-replaceable-work-unit-positions.md
  - docs/research/kernel-0/substrate-reduction/Binding-content-outside-the-holder.md
related_documents:
  - docs/research/kernel-0/Combining-current-authority-and-historical-results.md
last_updated: 2026-12-01
---

# Sharing tenure labels across effect guards

Several replacement grants can reuse a finite label alphabet when the actual effect guards can distinguish their authorized request shapes. Existing still-deliverable old requests restrict which labels each new grant can use. For simultaneous activation from a known protected cut, the exact feasibility test is a list coloring problem. When every pair of new grants conflicts, it reduces to a matching.

## Decision and inputs

The [one-position reuse result](Tenure-reuse-and-delayed-admission.md) requires that old requests able to match a new tenure's credential cannot reach the consequential guard. The [selective replacement result](Independently-replaceable-work-unit-positions.md) distinguishes the authorities that must still work after replacement. The live question here is how much label evidence is needed when effects can distinguish some origins from authenticated request context, but several positions share a finite label vocabulary. This is a codec and admission question, with no assumed kernel object for a tenure.

Fix one protected selection cut with a finite set `G` of grants that must be usable after it. Some may be retained grants with labels already fixed. A guard observes an authenticated label `t) and a trusted request shape `x`. Include the actual consequence, bound effect and every other observation available for current admission in x. It has no separate trusted origin identity. An authority issuer can authenticate the label and request together. A caller cannot borrow a differently assigned label by changing its own messages. Protection of issuance and completeness of the ingress paths remain premises.

For each grant g, let `D_g` be the shapes physically or logically deliverable under that grant and let `answer_g(x)` be the required fresh admission result for a shape in that set. A permitted acceptance includes whatever attribution the interface promises. Invalid but deliverable requests are included and require denial where specified. An unaccepted old request in flight under a retired grant requires denial. Historical receipt queries use their separately bound authority and are outside this fresh admission alphabet.

Old deliverable grants have fixed labels. The protected owner knows a sound description of their still-possible shapes after the cut, including independently retained copies or any continuing means of valid issuance. The exact result below uses exact sets. An overapproximation can reject a feasible allocation and is safe if every actual case is covered.

## Exact allocation criterion

Say g and h conflict when some common deliverable shape requires different answers for them. Build a graph on G with an edge for each such conflict. For each g, start with its allowed label set, possibly a singleton for a retained grant. Remove the label of any retired grant that conflicts with g on a still-deliverable shape. Call the remaining set `L(g)`. In the retired comparison, the answer is denial. A candidate activation can implement all the stated admissions exactly if and only if it can assign labels so that:

- g's label lies in `L(g)`;
- adjacent grants have different labels.

**Necessity.** A violation gives two permissible deliveries with equal observed `(t,x)` and different required answers. Choose the effect and trusted observations at the shared guard. Deliver either a current request or the conflicting other grant's request first. No rule using that input can guarantee both exact outcomes.

**Sufficiency.** With such an assignment, consider any observed `(t,x)`. All compatible grants with that label agree on the required answer. If one is retired, a compatible current grant cannot require acceptance, by the list condition. Among current grants, differing answers would violate an edge. Use the common answer, and deny observations with no eligible positive. This defines an effect guard for the observation model. Selecting the new binding and enforcing that guard at the actual effect are still required. The proof can be repeated after cut changes only if the lists and possible delivery paths remain sound.

If the current conflict graph is complete, this is a distinct representative from each list. The exact criterion is `|⋃_{g∈S} L(g)| ≥ |S|` for every subset S of G. In particular, a globally large vocabulary does not guarantee compatible fresh grants. If two conflicting targets can both use only the same one label after old deliveries are accounted for, either target works alone but the batch cannot activate both. Any way to proceed needs an extra admissible label, a fence that removes a specific old conflict, or a finer trusted context at the effect. Delaying one grant is valid only where the profile allows it.

## Which distinctions can be shared

- Two grants with the same label and disjoint authenticated effect shapes need no additional origin evidence for those shapes. Their independent replacement can still require independent protected selection.
- Two grants can conflict even if their **permitted** requests are disjoint. If an invalid request of one can arrive with the shape of another grant's permitted request, the shared label admits the wrong source. The shape sets must include deliveries that the effect guard is required to reject.
- A stale grant whose old requests cannot match any positive of one planned grant need not consume a label for that grant. This is a local transport and observation condition, not a requirement to empty unrelated queues.
- Exact attribution matters. When overlapping current sources are both allowed to cause an effect, an interface that observes the exact issuing tenure still distinguishes their answers. Omitting that attribution weakens the result contract and can remove a conflict edge.

**Cheapest falsifier.** For a reused label, find one same-shape delivery whose required fresh admission or attribution differs across possible issuers. Hold all other current evidence fixed and compare the replies and actual effects. For a fully conflicting batch, a subset of grants whose combined available labels are fewer than its size proves that progress of the whole batch cannot follow from that alphabet and the stated stale envelope.

**Assurance.** This is an exact hand proof for finite frozen issuer semantics and declared ingress observations. It does not select a credential mechanism, certify a current host, prove that old exposures are known at recovery, or promise an online allocation strategy under unannounced future grants.
