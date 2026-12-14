---
title: Reusing tenure labels over future replacements
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Sharing-tenure-labels-across-effect-guards.md
  - docs/research/kernel-0/Binding-early-reservations-for-several-futures.md
  - docs/research/kernel-0/Recovery-as-repeated-decisions.md
  - docs/research/kernel-0/Independently-replaceable-work-unit-positions.md
last_updated: 2026-12-01
---

# Reusing tenure labels over future replacements

A finite tenure alphabet can admit every proposed future separately and still fail an irrevocable grant selected today. If the caller must preserve an unaffected current credential across replacement, the owner needs a common early assignment for the permitted alternatives, or a repeated safety and progress policy. The obstruction can occur with two labels and two possible future scopes.

## Decision and model

[Shared tenure labels](Sharing-tenure-labels-across-effect-guards.md) gives an exact list-coloring test at a fixed activation cut. A [resource reservation comparison](Binding-early-reservations-for-several-futures.md) separates planning by scenario from an irrevocable early choice. Here test the conjunction of safe finite credentials and non-disruptive selective replacement across a succession of cuts. An unaffected issued binding cannot be invalidated just to repair an allocator's earlier choice. Its older still-valid request shapes must remain usable.

The authority guard observes a label and a trusted request shape. Required decisions differ for a current granted shape versus a matching stale shape. When exact attribution is promised, two current issuers of the same allowable shape also conflict if observed only through that label. Assume protected labels cannot be forged and exposures cover every still-deliverable or issuable request in the profile. Old historical outcome queries have their own bindings. No layout, provider, or timing premise is needed.

## Two feasible futures with no common early grant

Use labels a and b and three trusted shapes x, y and z at the relevant effect boundary. Old, denied requests carrying label a can still reach shape x. Old, denied requests carrying label b can still reach shape y. Neither old grant can deliver z. An initial live grant G serves z and can safely use either label. Assume the promised effect attribution distinguishes the accepted issuer, and assume the declared delivery sets exclude other cross-shapes.

Later the environment asks for exactly one of these alternatives while G remains current:

| Future grant | Required shapes | Reason its only label is fixed |
| --- | --- | --- |
| Hₓ | x and z | Label a would confuse a current x with the old denied x, so Hₓ must use b. |
| Hᵧ | y and z | Label b would confuse a current y with the old denied y, so Hᵧ must use a. |

For either future, G and the new grant conflict on z. G=a serves the Hₓ future and G=b serves the Hᵧ future. If the promise requires committing G before the future is known and then serving either requested new grant without interfering with G, there is no feasible choice. If G's original label continues to be accepted at z, issuing it a new label in addition cannot remove the original conflict. Removing the old label needs authority to interrupt the original credential or trustworthy proof that its remaining uses cannot reach the conflicted guard.

The worlds use the same old exposures before the early grant. The failure comes from the required **future** positive shapes. There is no need to reveal an old exposure after it was incorrectly classified. A finite alphabet that can be reused by one work position in isolation still needs a progress proof for the promised selective replacement profiles.

## A dynamic certificate

At each public cut retain the effective current assignments and the information needed to bound old exposures at each protected consequence. Determine which admitted transitions can add, fence, or remove an exposure or activate a new set of grants. For a finite reference profile use a game:

1. The environment chooses any permitted next request, exposure change or observation.
2. The protected owner chooses an actual assignment and transition, preserving unaffected bindings and allowing every required new positive.
3. An unsafe observation, stale acceptance, or inability to perform a required admission is a losing cut.

A set of protected cuts is a sufficient invariant when, from every cut in it and for every permitted next environment choice, there is a legal owner response into the same set. Each response must pass the actual conflict and stale-exposure conditions before exposing any new authority. Conversely the cuts from which a policy can guarantee the declared repeated safety and enabled response obligations form such a set, once the compared states retain all information available to the policy. If the owner cannot distinguish relevant environment states, use a common response valid on their whole possible set. This is the repeated-decision criterion applied to authority reuse. [Repeated decisions](Recovery-as-repeated-decisions.md)

This certificate is about discrete response opportunities. It does not promise that an environment, admission resource or closure primitive will finish under arbitrary delay. When the reference permits deferral instead of immediate activation, the waiting states and progress obligations must be represented separately. A policy that always defers provides no positive replacement.

## Practical distinctions

A larger shared alphabet can give flexibility in this example. A trusted finer shape at the actual effect can separate the z cases. Delay the early label choice where G's promised use permits it, or arrange an acknowledged fence for the particular old x or y exposure. Allowing an explicit refresh of G changes the independent-continuity profile. None of these requires making a name globally unique forever. Each has a separate authority or observation cost.

**Cheapest falsifier.** Keep G's assigned credential live, select the future whose only compatible label equals it, and try jointly to accept all current requests and refuse the delayed old ones. Compare with both separately feasible histories, so a safe permanent block cannot pass as selective replacement. For a different proposal, check closure of its claimed set of cuts under every permitted successor.

**Assurance.** The two-future witness and invariant criterion are hand deductions. They depend on exact effect-side observations and a bounded model of allowed futures. They do not claim actual transport exposure is known, native admission conformance, or an execution-time bound for a strategy.
