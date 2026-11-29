---
title: Which bounded transition checks can be removed?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Timing-obligations.md
  - docs/research/kernel-0/substrate-reduction/Event-driven-boundary.md
  - docs/research/kernel-0/When-separate-checks-prove-one-legal-effect.md
last_updated: 2026-11-29
---

# Which bounded transition checks can be removed?

The pinned transition law builds a candidate and validates its full invariant. For initialized legal states and the authentic 148-template catalog, the whole pre- and post-image Boolean checks can be removed as runtime operations. Only grant and work-field updates retain state-dependent postconditions. Delegation reduces to a profile constant. The rest of the invariant follows from the starting representation and how the individual update paths are constrained. The proof preserves resolved denials as well as positive histories.

## Established evidence and target

The [provisional semantics](https://github.com/rock-solid-sites/ASES/blob/00086d1722a22b481daa834b1e2b0f1a2d3e2b9e/docs/research/kernel-0/Kernel-0-Abstract-Semantics.md#parameters-and-meaning) treats guard, effect and invariant as a decomposition for reasoning. The [direct RTL step](https://github.com/rock-solid-sites/ASES/blob/c03bf1c470e54f51c299cb3347c547eeeae0e5ce/docs/research/kernel-0/direct-rtl/kernel0.v) explicitly checks `valid_state` on both the input and the candidate. The [fixed ingress](https://github.com/rock-solid-sites/ASES/blob/ac9d128e984dddecbbf08c810a9cfc53e9754ac9/docs/research/kernel-0/Kernel-0-Ingress-Reduction.md) preserves that law and connects a protected origin. This investigation keeps the bounded consumer policy, fixed source observations, whole effects and replies. It asks which parts of the current computation can be discharged as construction invariants. It uses [the pinned executable semantics](https://github.com/rock-solid-sites/ASES/blob/00086d1722a22b481daa834b1e2b0f1a2d3e2b9e/docs/research/kernel-0/kernel0_finite_model.py) as a reference interpreted on its declared catalog, with no inference from raw-word equivalence.

## Exact residual conditions

Start from a legal image at the commitment predecessor. Keep all rules about origin, the submitted effect, current rights, non-reuse and well-formed values. “Left” is the single-occupancy position shared by a0, a1 and a2. a3 is the other position. “Exclusive” forbids simultaneous occupancy, and “coupled” forbids work bits x=y=1.

| Operation on a candidate that passes its ordinary guard | Additional condition equivalent to the whole post-image invariant |
| --- | --- |
| Establish from absence | None. Its legal predecessor is the single all-zero absent representation. The resulting initialized work and authority satisfy the invariant. |
| Grant nonzero rights to a fresh lane | Left target requires vacant left position. In exclusive mode it also requires vacant right position. a3 target requires left vacancy only in exclusive mode. Freshness already proves that the target itself has zero rights. |
| Restrict to a subset of a currently active lane | None. Active slots can only disappear. Restricting a linked parent intersects child rights with the new mask and removes the child link when it has no rights. Restricting the child to zero also clears its link. |
| Replace a live left lane with an unused left lane | None. It moves the sole left occupancy, copies complete old rights, and removes any attached child. It does not add a second occupant. A manager-granted a3 need not be removed in the nonexclusive modes. |
| Delegate nonzero rights within a live left lane's rights to fresh a3 | Always permitted by the postcondition in the two nonexclusive profiles. Always denied in exclusive mode because it would add an occupant while its parent remains active. The exclusive circuit need not construct the candidate. |
| Accept bounded content | None. The content bit supplies the entire declared alphabet and does not affect the work and authority constraints. |
| Set, flip, resume, or write a pair | The only postcondition is that the resulting pair is allowed in the selected profile. For set or resume in the coupled profile a written one needs the other bit to be zero. For flip it suffices that the unchanged bit is zero. For a pair, value 3 is always denied in the coupled profile. |
| Mixed worker effect | Always denied. No candidate need be constructed. The rule provides the attributed denial if this request was submitted. |

The three operation families with a surviving postcondition are grants, delegation, and work-field writes. Delegation reduces to a build-time profile constant. Active membership implies issued in every legal image, so the second fresh-lane test for zero current rights is redundant. For delegation the contained nonzero requested mask also implies the parent has nonzero rights. A worker request for set, flip, accept, resume or pair always needs a nonempty rights mask. Passing its rights test therefore implies the image is established, given the absent representation. No arbitrary work or manager guard is implied by that deduction.

For a source that can drive any raw lane payload, removing the decoder would change which offers can be submitted or resolved. Protected fixed operation/operand paths can remove some *runtime classification* if they make illegal combinations unavailable at the claimed boundary; the connector or physical grammar must justify that exclusion. A submitted catalog request that is denied in the source must not disappear into an unsubmitted event under exact reply comparison. This includes the mixed, exclusive delegation and coupled pair-3 cases. Structural denial can respond without constructing a successor.

## Why the earlier invariant can leave the runtime

At initialization the stored image is legal. Transition from any legal image either stutters on denial or preserves legality with the residual row. By induction all reachable stored images are legal, so re-evaluating the same pre-image condition cannot distinguish a case within the stated model. The proof replaces checking validity on each operation with a trusted initialization, constrained update paths, and whole publication. An image altered below those paths or restored outside the cut is outside the induction. An initial arbitrary register word, corrupted state, raw-input test that bypasses the grammar, or observer who can see intermediate fields cannot use this elimination argument.

A well-typed output is only useful if the intended operation remains the same. For instance, mapping a requested illegal pair to a different legal pair checks the invariant by construction and still violates the declared effect. A saturated setter has the same defect under an exact setter policy. Whole denial with no effect is what allows the specialized guards to preserve the original law.

The residual table is a semantic simplification. It does not establish that a compiler currently resynthesizes to fewer physical gates, that extra safety checks have no value under a stronger fault model, or that a live circuit already implements the specialized relation. A physical change would need separate admission and correspondence evidence.

## Mechanical check and next question

[InvariantSpecialization.lean](proofs/InvariantSpecialization.lean) proves the rows and redundant fresh-lane check over all bit values in an explicit representation of the source's legal fields, for arbitrary settings of the two profile constants. A single pair theorem covers set, flip and resume successors by substituting the named changed and unchanged fields. The proof uses Lean 4.19.0's bit-vector decision procedure, including reflected Boolean reduction on some obligations. Source comparison establishes the operation-by-operation transcription. The proof is neither RTL miter evidence nor empirical synthesis. The next question is whether the live state itself can omit redundant identities, eager child attenuation and omitted internal history while retaining the exact consumer observations.
