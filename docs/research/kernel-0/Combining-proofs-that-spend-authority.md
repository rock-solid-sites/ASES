---
title: When can authorization proofs be combined if they spend a right?
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Grounding-delegated-authority.md
  - docs/research/kernel-0/When-separate-checks-prove-one-legal-effect.md
  - docs/research/kernel-0/When-reservations-need-specific-resource-backing.md
last_updated: 2026-11-29
---

# When can authorization proofs be combined if they spend a right?

A live reviewer role can justify several different decisions under one profile. A one-use approval or a unit of escrow cannot justify several uses simply because the authorizing proof is still valid. The distinction changes the semantics needed from a proposed CONNECT or ORDER mechanism. An exact derivation of persistent permission must compose with an accounting proof about what each effect consumes. [Grounded delegation](Grounding-delegated-authority.md) · [Girard, *Linear Logic*](https://doi.org/10.1016/0304-3975(87)90045-4)

## Static joint authorization at one coherent cut

Fix a batch of effects that must all succeed together, a set of currently available uniquely named tokens and reusable eligibility facts already verified. For effect e, the policy specifies a family S(e) of sufficient token sets. One admissible set in that family must be consumed completely and only once. A token can belong to many candidate sets. Each family already incorporates the eligible actors, scope, operation, and independent reusable approvals. A token does not authorize a different audience or route just because it has the right nominal class. The effects neither create new tokens nor change each other's nonconsumable guards in this comparison.

The batch can be authorized iff it can pick one supported, available set per effect with no token in two picked sets. Necessity follows from a concrete operation's consumption record. Sufficiency follows from the declared semantics: atomically record the chosen sets spent and commit the whole authorized effect, or provide an independently checked equivalent at actual effect owners. If the operation is split across separate decisions, a plan remains valid only while other callers cannot steal its assigned tokens or change its other premises.

Two effects each requiring the same last token both have valid individual proofs. Their conjunction is infeasible. A cached proof can authenticate which token or approval an actor presented, but a fresh check must still establish its availability or protected reservation. Anchoring a proof to a live parent grant establishes no remaining one-use capacity unless the parent guard includes that stock. An identity or signature can be copied while the consumption right remains unique. [Binding separate checks](When-separate-checks-prove-one-legal-effect.md)

## Where allocation stays simple

With one required set per effect, verify availability and disjointness directly. If each effect consumes exactly one token from an eligibility set, a bipartite matching gives an exact choice. So a generic transaction engine or logical proof checker is unnecessary for these narrow static cases. Matching viability after irrevocable assignments has its own correspondence obligations. [Specific backing](When-reservations-need-specific-resource-backing.md)

When effects can choose among two-token supports, deciding if the full batch is feasible is already NP-complete. In a three-dimensional matching instance with equally sized X,Y,Z, create one required effect for each x∈X. Its allowed token sets are the pairs {y,z} for triples containing x. Give Y and Z disjoint token identities. A disjoint choice for every effect gives a perfect three-dimensional matching and conversely. An explicit chosen support per effect is a polynomially checkable certificate. The hardness statement needs no scheduling, failed owners or dynamic grants. For a small trusted interface, a candidate planner can supply token assignments and a separate checker can validate them without trusting optimal search results. [Karp, *Reducibility Among Combinatorial Problems*](https://www.cs.umd.edu/~gasarch/BLOGPAPERS/Karp.pdf)

## Failure can turn a previously valid token into a second use

Consider one spent token and an effect completed while its old authenticated grant remains retained. If recovery selects an older image with the token still available, the persistent authority proof can remain grounded and yet the consumption invariant fails. Separate positive proofs for two calls cannot establish that a common guarded update prevented such duplication. Recover consumption or close every old use path and reconcile the actual final effect before making the token available again. An irreversible external effect that occurs outside the protected ledger requires its own linked evidence. Treating uncertain external outcomes as refunds by default also violates the intended stock bound. [Allowance transfer](Transferring-and-reclaiming-resource-allowances.md) · [Eventless closure](Recovering-cancellation-without-retaining-every-attempt.md)

**Disposition.** In the native and historical comparison, distinguish a reusable authority relation, proof of identity and a consumable authorization. The static model proves which concrete proposed choices can coexist. It does not require a linear-logic engine or a general resource primitive. If required physical effects can escape the consumption boundary, the remaining obligation is actual conformance to the chosen spending contract. No effect-bearing test was run.

## Mechanized obligations

The [Lean proof](proofs/ConsumableSupports.lean) verifies that joint selection supplies individual proofs, that a forced common token refutes joint feasibility, and the smallest two-effect counterexample. Run `lean docs/research/kernel-0/proofs/ConsumableSupports.lean` on Lean 4.19.0. All three obligations checked without additional axioms. Matching complexity, crash behavior and actual enforcement are deductive or pending as stated above.
