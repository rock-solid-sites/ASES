---
title: Which internal reset observations can be omitted?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Monotone-fixed-evaluation.md
  - docs/research/kernel-0/substrate-reduction/Repeated-offers-without-a-clock.md
  - docs/research/kernel-0/Minimum-revalidation-at-commit.md
last_updated: 2026-11-29
---

# Which internal reset observations can be omitted?

When a new computation is already bound to a legitimate new offer, eliminating every old internal signal is stronger than necessary for correctness of its result. Only old signals that could jointly activate a wrong output term matter. There is an exact proof obligation for selective clearing in a stated residual-signal model. It does not give permission for an older offer to count as a new occurrence.

## Target and assumptions

The [monotone evaluation result](Monotone-fixed-evaluation.md#external-reset-does-not-prove-an-internal-reset) shows why collecting an external all-clear can miss a still-high internal branch. Requiring every internal node to report a reset is sufficient in some implementations but can add a large acknowledgment network. The question is which observations can be erased without permitting a wrong candidate result. The [earlier observation criterion](../Minimum-revalidation-at-commit.md) uses distinguishing sets for post-interference state. The construction here derives the actual hazard sets for reusable monotone evaluation.

Take a fixed Boolean realization in which an asserted output can be caused by one of a family of positive terms. A term is a set of **branch or sink-local signals** all required high on that route. Include any pending intermediate output that can bypass later term evaluation as its own hazard path. The proof is relative to this declaration of all consequence-bearing terms. It does not allow treating a signal at its source as evidence about an independently delayed sink.

For an already authenticated new offer and its qualified predecessor, let N be the complete set of correct new signals for the evaluator. They may arrive in any order. Let O bound the old signals that can survive to this cut. A subset C of O is known to have cleared, and those old assertions cannot return. Every subset of remaining old signals may still be high while new signals arrive. The exactness argument assumes the largest remaining combination is possible. If structure excludes simultaneous residues, using their union gives a conservative test. Neither the existence of a next offer nor its authentic identity can be decided from these stale signals.

## Exact hazard condition

The largest visible support is N∪(O∖C). A wrong output term T is thus impossible if some member of T lies outside that support. If T already includes a signal outside N∪O, it was impossible even without observing a clear. Otherwise its **only** removable signals are the old-only ones T∖N. Confirming a clear for a signal in N does not block T, since the new phase can assert that signal again.

Therefore the smallest sufficient reset observation set is a smallest hitting set of

```text
T ∖ N  for each wrong term T with T ⊆ O ∪ N.
```

If the set for some term is empty, a wrong term can fire under the entirely new data. No reset protocol can repair that law or its binding. If all nonempty sets are hit, each wrong term lacks at least one mandatory signal at every allowed partial arrival. Conversely, a missed set gives a counterexecution in the exact model. Retain all its old-only signals and deliver the necessary new rails before other withdrawals. The whole term can then fire. Correct terms whose signals all belong to N remain possible under eventual delivery, regardless of whether some old signals are deliberately left unobserved.

For the dual-rail OR transition from old 00 to new 10, consider the wrong zero term using X₀ and Y₀. N contains Y₀ but not X₀. Only the old X₀ branch has to be known clear for this term. Confirming old Y₀ low alone is useless because new Y₀ can return while old X₀ is still high. A correct next offer and a separately bound effect enable can reuse signals known equal across phases. This is a reduction of reset observations, not removal of the event delimiter.

For a static reset wiring shared by a family of old/new cases, take the union of their hazard families and hit all of them. It may be cheaper to compute this once than to decide per phase which wires matter. There is no general cheap minimization procedure implied. An arbitrary hitting-set instance is the special case with N empty, all term signals in O, and one monotone wrong-output term per set. Including actual permitted transitions can eliminate some hazards before any hitting-set problem is formed.

## Remaining proof at the effect

If new capture and old clearing share a control line, the effect must still be bound to the new submitted cause. A correct-looking survivor of the same value can otherwise duplicate a previous completion even though it cannot cause a wrong value. If physical fork or inertial behavior permits a stale high signal to arrive after its supposed clear, the selected observation is unsound. If legitimate candidates can fail because the selected clear is delayed, liveness needs its own contract. The result locates sufficient evidence at relevant signal consumers and leaves distinct which physical wire or protected device establishes it.

[SelectiveReset.lean](proofs/SelectiveReset.lean) proves the exact wrong-term separation criterion for arbitrary signal types and checks both OR branch controls. The derivation contains no electrical model, layout, power-loss claim or new circuit trial.
