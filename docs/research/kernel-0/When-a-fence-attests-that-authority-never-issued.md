---
title: When can a fence also prove that an old approval never issued?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/When-acceptance-and-cancellation-votes-can-stall.md
  - docs/research/kernel-0/Which-gates-must-fence.md
  - docs/research/kernel-0/Recovering-cancellation-without-retaining-every-attempt.md
last_updated: 2026-11-29
---

# When can a fence also prove that an old approval never issued?

A voter can stop issuing approvals now and still have sent approval evidence earlier. Those votes may already form an escaped certificate, or matter as a promised historical decision even if the effect was fenced. Negative evidence about earlier issuance is therefore stronger than a present disablement. The two claims can share one transition only when it binds and retains each fact separately. [Residual fence checks](Which-gates-must-fence.md) · [Irrevocable terminal votes](When-acceptance-and-cancellation-votes-can-stall.md)

## A permanent refusal with a truthful history claim

Fix one attempt and a known voter roster. Suppose every admissible acceptance certificate needs a set from family A. A voter can issue a claim “I have never supplied an acceptance vote for this exact attempt, and will not do so”. It may do so only under a protected decision that checks its complete old issuance history and disables future acceptance voting before the claim is exposed. Different voters can make those decisions at different times because each exclusion remains true. The signed meaning binds the roster, namespace and attempt incarnation. An old snapshot, a current disabled flag or an expired vote cannot establish the historical half unless a separate observation covers all earlier issuance.

If the never-voted set H intersects every A∈A, no qualifying certificate can have been assembled before the cut or be assembled later. Each possible certificate requires at least one member whose vote was never issued and cannot be issued. Conversely, if some admissible certificate set is disjoint from H, and every other voter is unconstrained by the retained evidence, their votes may already have escaped while the observed refusal claims remain identical. The corresponding two-world witness distinguishes absence of approval from closure of fresh traffic. The criterion is exact relative to this complete set-of-voters model. Other sound evidence can further restrict the allowed certificate families.

For any threshold a out of n, the exact requirement is n−a+1 distinct truthful never-voted claims. With n=3 and a=2, two current disabled flags alone still allow a history with two earlier votes. Two qualified never-voted claims exclude it. The [Lean proof](proofs/NegativeVoteEvidence.lean) checks the threshold arithmetic and the separate future/past observation pair. If accepted votes are known to be revocable at the physical gate, a later fence may block their delivery without making an earlier approval unissued.

## Reuse depends on what the contract makes consequential

- If a qualifying approval is itself an irrevocable selected obligation, recovery must preserve or reconcile it even when every gate closes. A final journal showing no delivered effect does not eliminate the obligation.
- If only actual effect acceptance matters, an already assembled approval can remain distinct from an accepted effect. Complete final effect evidence granted by the actual closed sink can justify a different cancellation contract.
- If an old attempt may be acknowledged as selected before even producing an approval certificate, a witness ruling out that certificate does not distinguish unselected from previously selected. Such observations need their own survival proof or a deliberately weaker response.

The safer native comparison depends on whether the selected F3 reservation, escaped authority evidence or the actual F4 effect is the consequential event. The present source and earlier capture preserve these distinctions. They do not establish a voter protocol or tell recovery that a historical refusal can be issued after losing the original vote ledger. [Native selection recovery](Recoverable-owner-selection.md) · [Final effect extent](Custody-at-an-admission-closed-cut.md)

**Disposition.** Use disjoint observables for future closure, proof of no historical approval and proof of no effective delivery. One certificate may carry more than one observable if its protected state and actual paths justify them. Lean 4.19.0 verifies the count and counterexample. No new native or distributed trial was run.
