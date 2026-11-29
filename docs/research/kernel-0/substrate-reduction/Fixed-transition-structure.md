---
title: Can fixed structure realize the entire finite transition law?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Combined-event-level-realization.md
  - docs/research/kernel-0/substrate-reduction/Irreversible-versus-reusable-storage.md
  - docs/research/kernel-0/substrate-reduction/Ordering-overlapping-supports.md
last_updated: 2026-11-29
---

# Can fixed structure realize the entire finite transition law?

Any finite exact observation quotient with a protected finite offer alphabet has an event-level realization in which allowed transitions are fixed connections. Retain one selected location. A captured offer can use only the matching route from that location. Moving selection and delivering the route's fixed reply implements the step. This gives a constructive limit on how much machinery an exact finite law requires, while exposing why storage, protected occurrence and effect control remain.

## Turn the law into fixed connections

The [direct RTL](https://github.com/rock-solid-sites/ASES/blob/c03bf1c470e54f51c299cb3347c547eeeae0e5ce/docs/research/kernel-0/Kernel-0-Direct-RTL-Result.md) established practical bounded feasibility with a fixed computational network rather than an enumerated table. The [combined event construction](Combined-event-level-realization.md) further scopes clock elimination. To test whether any runtime evaluation of the full law is intrinsic, use the following less compact static construction.

1. Place each reachable authoritative image, or each class of an exact observable quotient, at a distinct fixed location. Give the current location one protected mutable selection. Decode observations from that location's immutable image description.
2. For every location and submitted offer symbol, build the single route selected by the reference relation. The route has a static destination and exact reply. A deny or committed stutter may return to the same location and still deliver its specified attributed reply.
3. Capture an actual protected offer and bind its use to the current source location. A route from an unselected location cannot be used. Moving selection once along the matching route is the whole abstract effect. If a protected reader can observe a transfer in progress, it must defer or see a coherent permitted endpoint.
4. Begin at the fixed initial location. Induction over actual transferred selections gives the exact successor and reply for each captured offer. Conversely every finite sequential symbolic history can follow those routes, provided the actual protected local transfer for each offer takes place. No proof of progress follows from the presence of a connection.

This removes a writable program and the evaluation of guard, effect and invariant as separate run-time operations. The static routes implement a fixed decision and still count as hardware. The [state counts](Retained-information-in-the-bounded-model.md) and 148-symbol catalog would give 2,469,824 fixed route entries summed across distinct builds of the three bounded profiles, including stutters and denials. This explicit upper bound may consume more hardware than RTL factoring. The benefit is a proof by construction that general programmability is no prerequisite for the finite law.

The protected substrate must establish exactly one selected location at consequential boundaries. If two paths can consume the same source selection without one closing it for the other, both destinations can become active. The fixed table could be entirely correct while that execution violates the law. A nonduplicating local transfer and correct observation remain separate assumptions. One location marker also does not mean one bit of trustworthy information, since all distinguishable locations count.

## Generalization and limits

Exact finite representations generalize to arbitrary finite state alphabets, not merely the supplied register model. If there are N distinguishable states and R possible labelled replies, an input symbol can abstractly be identified by its function from the N states to a successor and reply. There are at most (N·R)ᴺ such functions. This quotient of input meanings can exist even when raw inputs are unbounded. It does not establish a finite protected classifier of those raw inputs. Where effects distinguish actual payload bytes, a finite summary must retain their binding or the output/effect alphabet is itself larger. [Outsourced content binding](Binding-content-outside-the-holder.md)

For any finite number of disjoint independent locations with finite local laws, replicate the construction, with no shared selection or sequencing apparatus. An event changes only its local tile and the proof applies to each local projection. If every combination of local states is reachable and their local observations all remain available at quiescence, the exact joint alphabet is the product of the local alphabet sizes. Adding positions increases the combined retained information even when no central state or processor is needed. Interacting routes can share a local selection boundary or use the earlier [overlap criterion](Ordering-overlapping-supports.md) when their local observations agree. A new global observer that demands an atomic joint snapshot changes the interaction supports.

[StaticTransitionGraph.lean](proofs/StaticTransitionGraph.lean) checks the unique reference edge, one-selection transfer and the necessity of binding the matched edge to the actual selected node. This uses fixed local cuts and says nothing about a fabricated device, dynamic rewiring, arbitrary live observers or the circuit costs for storing the routes.
