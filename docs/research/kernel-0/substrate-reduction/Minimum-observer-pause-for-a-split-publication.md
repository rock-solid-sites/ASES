---
title: Minimum observer pause for a split publication
version: 0.2.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/When-split-authorities-can-publish-separately.md
  - docs/research/kernel-0/substrate-reduction/Releasing-supports-after-publication.md
  - docs/research/kernel-0/substrate-reduction/Publication-without-pausing-readers.md
last_updated: 2026-12-01
---

# Minimum observer pause for a split publication

Independent switches can implement one abstract change by deferring selected observations across installation. For a fixed switch order in the single-change model, the smallest set of observers to pause is a vertex cover of the pairs that could expose new then old. If the switch order can be chosen freely, the smallest set is a directed feedback vertex set of the observation-order graph. An independently observable publication event can fix the abstract cut and require a larger pause.

## Decision and model

The live question is how much exclusion a split implementation needs for the declared observation semantics. The [earlier split-publication result](../When-split-authorities-can-publish-separately.md) gives the ordering inequality with every observer open. Here compare selectively blocking observers with coordinating every switch.

Consider one successful operation changing the current observations on finitely many surfaces. Each independently switches once from old to new, at a distinct time within the operation. Single-surface reads are coherent and can be completed in a gap between switch times if admitted. A paused surface has no successful current read during the entire installation interval. Its earlier admitted conflicting reads have already completed or become isolated snapshots. Before and after the pause the result is respectively old and new. The operation interval includes all switches and the pause. Reads and the mutation are required to admit an abstract single switch within that interval.

Let the directed graph `D` contain `i→j` if some required observation history can complete a read of i and then take a read of j, with both interposable in any interval where the surfaces allow it. Include cross-caller edges whenever those observations must share a real-time order. Include every strict ordered pair relevant to the required projection, even if the order is induced by intervening activities. This result uses that pairwise exposure model. A joint read that combines fields must also be modeled or separately proved coherent. First suppose the abstract switch may be placed wherever the observations allow within the operation interval, without an independent exact publication observer inside it.

## Fixed switch order

Write `tᵢ` for the physical switch of i. Form the undirected graph `H` with an edge `{i,j}` for every `i→j` with `tᵢ < tⱼ`. The exact pause condition is to pause at least one endpoint of each edge of `H`.

**Necessity.** If both endpoints stay open, a read of i can complete as new before a read of j returns old between those switches. Abstract new requires the operation before the first read, and abstract old requires the operation after the second. That pair refutes the promised current history even if the writer waits for every raw switch before replying.

**Sufficiency.** Any successful observation at a paused surface reads old before the installation interval or new after it, and so cannot contribute a new-then-old inversion with another read. Among unpaused surfaces the cover excludes all inverted pairs. In every required projection, place the abstract switch after all completed old observations and before all completed new ones, respecting the relevant order and operation interval. With linearizing point reads this is a cut in the required order. There is no earlier new constrained before a later old. A whole joint history requires its full pair order to be included. This proof is about observer exposure, so it does not authorize an independent effect during the pause.

Thus a minimum vertex cover of `H` is the exact optimum in this profile. The graph is determined by actual exposure and required observer orders, not by the number of stored fields. For example, if the only inversions share one central surface, pausing that surface covers them all even if the writer touches many fields.

## Switch order as a choice

If the owner can choose any strict order without other dependencies, among the unpaused surfaces it must have `tⱼ < tᵢ` on every remaining directed edge `i→j`. A directed cycle makes those strict inequalities impossible. Conversely, if the remaining graph is acyclic, a reverse topological order realizes all the inequalities, and the paused surfaces' switches can be interposed arbitrarily. Therefore the smallest pause set is exactly the smallest vertex set whose deletion removes all directed cycles. This changes if actual installation imposes extra order constraints or simultaneous observable switches are available. With extra order constraints, apply the acyclicity check to the reverse observer requirements plus the independently required installer ordering, retaining installer nodes and edges even when their observers pause.

Under full common real-time observation of every surface, each pair has both directions and at most one surface can remain open across distinct switches. Under weaker typed observations some dependencies vanish. Typed historical results can remain available under their own immutable bindings, since they do not enter `D` as current reads.

## Pause before an unknown switch order

The per-order optimum assumes the owner can bind the pause plan to the actual install order. If the order is chosen later by independent effect paths, require one plan to cover all allowed orders. Take the union of their inversion graphs. A fixed pause set is safe exactly when it is a vertex cover of that union. Every uncovered edge is realized by at least one admissible order and hence has the same two-read counterexample. A cover contains a safe cover for each realized order, which gives sufficiency.

If the install order can be any linear extension of a known partial order P, an observer edge i→j can be inverted exactly when P does not already require j before i. In that case adding i before j creates no directed cycle, so some admissible completion realizes the inversion. This constructs the union graph without treating a source-side intended order as guaranteed. If the admissible schedules have other correlations, use the actual condition that the inversion can occur.

For three surfaces a, b and c with observation edges a→b, b→c and c→a, each particular strict install order gives one or two inverted edges. In either case one paused observer can cover them. If any order may occur and the pause plan must be selected first, all three inversion edges are possible and the union is a triangle. Two observers must pause. Receiving a diagnostic report of the first switch afterwards does not provide the earlier certainty. Adaptive pause is a legitimate alternative only if the guard can close the required observer before the raw change becomes a consequential current observation.

## A fixed publication cut adds constraints

Now expose the exact publication event at `p` and require current reads ordered around it to agree with that cut. If a freely readable surface changes before `p`, new can be observed too early. If it changes after `p`, old can be observed too late. For every independently interposable comparison to the seal, a surface that switches at `tᵢ ≠ p` must pause across the disagreeing interval or derive its current result from the protected publication. In the full pause model this is an individual requirement, not an edge that can be covered by pausing another ordinary reader. For a subset of observers that can compare with `p`, impose this requirement only for their actual comparison directions and also cover remaining pair inversions. The vertex-cover answer without the seal is not a valid justification for exposing mutable raw fields beside an exact publication receipt.

This is why an immutable selection can lower exclusion. Observers that follow the protected selected value use the same abstract cut even if backing installation and decoding occur at different times. An in-place representation can use the selective pause proof where observers are allowed to defer and the reference permits the indicated cuts. For either representation, a successful claim about an uncontrolled independent effect still needs evidence from that effect.

**Cheapest falsifier.** Choose one uncovered new-before-old comparison and insert its two reads between the corresponding switches, or insert one read in a raw switch's disagreement interval with the observable publication. For positive coverage show a surviving open surface can return correctly during installation while paused surfaces resume with the new result. The requirement that paused uses eventually reopen is separate from safety.

**Assurance.** The cover, ordering, unknown-order and fixed-cut arguments are hand proofs for one successful change and the stipulated observation model. They do not settle overlapping publications, arbitrary partial observations, live multiread snapshots, or availability under permanent pause. Those profiles need their own composition and progress proofs.
