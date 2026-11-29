---
title: What does synchronous timing supply to Kernel-0?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Kernel-0-Evidence-Packet.md
  - docs/research/kernel-0/When-separate-checks-prove-one-legal-effect.md
  - docs/research/kernel-0/Minimum-revalidation-at-commit.md
  - docs/research/historical-idea-recovery/RESEARCH-QUESTIONS.md
last_updated: 2026-11-29
---

# What does synchronous timing supply to Kernel-0?

A periodic clock can be removed from the semantic contract. Four separate obligations remain at the authoritative effect boundary. Each is relative to declared inputs, protected observations, required success cases and failures. The coarsest admissible physical observation can vary with the reachable state and consumer contract. An interface that preserves the four obligations can have arbitrary gaps, preserve only a partial order, and leave collisions unresolved.

## Established evidence

The [current Evidence Packet](../Kernel-0-Evidence-Packet.md) and [Engine Vision](../../../architecture/Execution%20Engine%20Vision.md) require current authority, whole effects and continuation independent of executor survival. The [pinned abstract semantics](https://github.com/rock-solid-sites/ASES/blob/00086d1722a22b481daa834b1e2b0f1a2d3e2b9e/docs/research/kernel-0/Kernel-0-Abstract-Semantics.md) makes denial a no-effect resolution and allows a proposal to remain unresolved. It requires a common acyclic order for interacting commitments and relevant observed precedence. [Re-minimization](https://github.com/rock-solid-sites/ASES/blob/741abfb905a270a90cab62213cf74fcda257b223/docs/research/kernel-0/Kernel-0-Re-Minimization.md) retains the semantic distinctions and treats stronger recovery as a profile.

The [direct RTL result](https://github.com/rock-solid-sites/ASES/blob/c03bf1c470e54f51c299cb3347c547eeeae0e5ce/docs/research/kernel-0/Kernel-0-Direct-RTL-Result.md) supplies 4,945,272 bounded comparisons. The [fixed ingress result](https://github.com/rock-solid-sites/ASES/blob/ac9d128e984dddecbbf08c810a9cfc53e9754ac9/docs/research/kernel-0/Kernel-0-Ingress-Reduction.md) supplies 2,472,636 authentic comparisons and removes a runtime origin classifier under the fixed-lane contract. Its clocked interface submits on an edge with exactly one valid lane. No or multiple valid lanes yield no submission. The existing negative controls show that a torn request can encode another legal request, and that (1,0) during an atomic (0,0) to (1,1) publication can satisfy the invariant. These are abstract cut witnesses. Physical timing closure, physical isolation and holder durability were outside those results. R129 additionally records an inherited discrepancy outside the catalog, so any restatement here is restricted to the declared semantic domain. [R129](../../historical-idea-recovery/RESEARCH-QUESTIONS.md#r128r129--structural-research-interface-and-substrate-falsification)

## Conditions at the effect boundary

| Obligation | Sufficient boundary condition | What can be erased |
| --- | --- | --- |
| Capture | Each attributable resolution has the semantics of one allowed protected offer. Either capture an actual whole offer, or prove that the possible offers represented by the observation have a common allowed resolution and that every required resolution remains realizable. | Payload bits constant under the structural grammar, duplicate evidence and intermediate encodings with no distinct consequences. |
| Currentness | The captured offer has the same admissibility and whole observable successor as at the relevant predecessor cut. This can follow from exact observation or from a sufficient projection, stability or exclusion over the interval. | Unread state and stale data proved effect-equivalent to current data. |
| Publication | Every protected use or observation sees a legal pre- or post-publication cut consistent with its ordering constraints and effect granularity. On failure it either sees such a cut or remains unavailable where allowed. | Internal stages and physical transitions invisible to **all** protected consumers. |
| Interaction | All required observation and transition dependencies admit a common acyclic order with the corresponding legal local transitions. Fixed orders of unrelated actions are dispensable. | A global sequence, cross-domain wall-clock comparison and ordering constraints shown observationally redundant. |

These conditions describe refinement at the interface. Necessity applies to the semantic distinctions. An implementation need not expose a sampling primitive, supply exact input bits, snapshot its entire physical state or make every storage node switch at the same instant. If a protected sink reacts to an internal value, the sink is itself a consumer. A torn value can also borrow the *representation* of a legal state, so membership in the set of legal words is insufficient.

To make the information claim precise, at one decision point group compatible concrete situations by the entire trustworthy observation available to the resolver. For a deterministic decision, the outcomes allowed by **every** situation in that class must have a common element. A required unique outcome must agree with that element. This is necessary because one observation produces one decision, and sufficient for this point by choosing a common outcome per class. For exact deterministic service, the required result must factor through the observation. If rejection or abstention is allowed everywhere, this test alone can admit a vacuous machine. Keep the specified success histories separately and apply the test to their required outcomes. The result also says why a bitwise mixture is permissible only if the boundary has ruled out the conflicting possible situations or all compatible offers admit the same result. It gives no mechanism for discovering the class during execution. [Existing conjunction-of-checks result](../When-separate-checks-prove-one-legal-effect.md) addresses a different split, where each check sees a separate projection.

## Ordering from prescribed local histories

The pinned [parametric generalization P3](https://github.com/rock-solid-sites/ASES/blob/00086d1722a22b481daa834b1e2b0f1a2d3e2b9e/docs/research/kernel-0/Kernel-0-Generalization.md#p3-a-parametric-ordering-formulation) already proves the complete dependency-graph condition and rejects a small-cycle cutoff. The special case below uses given local projections as the certificate and applies it to protected observer events, without requiring a graph at runtime.

Suppose a finite occurrence history has a fixed product of components. Include in each event's support every component whose predecessor value can affect its guard, outcome or protected effect. Include invariant checks in those supports unless a separate preservation proof discharges them. Include protected observations as events, with the scope of each read or effect named. A composite event uses the **same vertex** in all its local histories. For every component the witness gives a prescribed local order of its events, with values from legal local replay. Add required causal and acknowledged-before-affected-initiation edges.

Under these premises, the resulting directed graph is acyclic exactly when the prescribed orders have a common replay. Necessity follows because any such replay respects each edge. For sufficiency, repeatedly remove a vertex with no incoming edge from the remaining finite graph. A nonempty acyclic finite graph has one, since following predecessors indefinitely would repeat a vertex. Replaying in the resulting order has the identical projection on every component. By induction, each event then has exactly its prescribed predecessor values on its support and produces the prescribed changes and observations. This is an existence check for given local orders. If two local writes have equal observed values and their relative order is unspecified, testing one arbitrary local order can reject a history that has another witness. Solving for witnesses is a separate question. The order used in the proof need never be computed or stored by a substrate whose structure already ensures the property.

For a sharp counterexample, begin with x=y=z=0. Concurrent A reads z=0 and writes x=1, B reads x=0 and writes y=1, and C reads y=0 and writes z=1. Each component can honor its own local order and the final state can be all ones. The reported successful guards force A before C, C before B and B before A. Every two-event restriction has an order, while all three do not. One current view per component and pairwise serializability therefore fail to guarantee a legal whole history. The same need for longer-cycle controls was already present in the pinned finite assurance fixtures. The construction here connects local histories and explicit observer support to an exact certificate condition. [Direct RTL result and separate model fixtures](https://github.com/rock-solid-sites/ASES/blob/c03bf1c470e54f51c299cb3347c547eeeae0e5ce/docs/research/kernel-0/Kernel-0-Direct-RTL-Result.md#verification-evidence)

An immediate reduction follows. If all supports lie entirely within one of several disjoint domains, all cross-domain invariants factor or are preserved separately, and the required cross-domain order edges cannot close a dependency cycle, no shared ordering mechanism is needed between those domains. A joint observer breaks the purely disjoint support premise unless its observation contract allows independent samples. Completion order on unrelated domains can be arbitrary. Response latency, submission identity, chosen abstract witnesses and actual physical occurrence continue to be distinct.

## Proof and next discriminator

[Timing.lean](proofs/Timing.lean) checks the observation-factor criterion and the three-edge obstruction, with acyclic two-edge controls. The graph-replay proof is given above. This analysis reuses the archive's [AD-019, AD-039 and AD-053](../../formal-computation-reuse-avoidance/ARCHIVE-FINDINGS.md) to account for mechanisms moved into a contract and to keep availability separate from occurrence. Work proceeds by asking which structural observation boundaries can enforce support-local order and whole publication while tolerating stalled activity. An actual asynchronous circuit, delay model or fault trial requires separate experiment admission. These deductions establish neither physical timing nor progress.
