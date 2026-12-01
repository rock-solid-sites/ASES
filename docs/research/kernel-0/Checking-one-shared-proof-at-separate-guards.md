---
title: Checking one shared proof at separate guards
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/When-separate-checks-prove-one-legal-effect.md
  - docs/research/kernel-0/Binding-receipts-to-parts-of-a-plan.md
  - docs/research/kernel-0/When-owner-evidence-proves-a-common-cut.md
last_updated: 2026-12-01
---

# Checking one shared proof at separate guards

Separate local checks can authorize a joint predicate when they all check the same proposed proof against their actual inputs. The proposal can be untrusted. The protected effect must still bind both checks to its one proof value and its one candidate. The number of possible proof values can differ sharply between policies over the same fields. [Factoring one effect check](When-separate-checks-prove-one-legal-effect.md) · [Static receipt binding](Binding-receipts-to-parts-of-a-plan.md)

## An exact bound for one common proof value

Fix finite local observation alphabets A₁,…,Aₙ. Let D be the known set of feasible joint tuples for the protected transition, G⊆D the legal tuples, and P⊆G the tuples for which a successful admission is required. Assume guards' observations capture the relevant policy distinctions and bind to the actual candidate and effect cut. If the reference forbids some candidate indistinguishable from a required positive tuple by all listed observations, first supply the missing decision evidence.

A proposer supplies a value c from a finite alphabet, and each guard i checks only c and its local observation. Actual admission requires every check to pass on the same c. For each c, let Aᵢ(c) be the local observations that pass. The joint accepted region with that value is `D ∩ ∏ᵢ Aᵢ(c)`. Soundness requires every such intersection to lie inside G, since an untrusted proposer can present any c. Completeness for P requires each tuple in P to lie in at least one of those regions, so it has some successful proof. Conversely every family of products satisfying these containment and coverage properties gives local guards by membership in the factors. Thus the minimum alphabet size is exactly the minimum number of safe products needed to cover P in D. The one-value case gives the ordinary conjunction of local filters. The independence restriction is local observation of one feasible joint instance, with no other coordination or input-dependent shared field outside the counted proof.

For two owners with all pairs feasible, these products are rectangles. Each is a complete bipartite subgraph of the legal-pair graph. Partial validity can change the minimum. For example, if the protected representation already enforces equality of the local identifiers so D contains only equal pairs, one accept-all value can suffice for the equality policy. Accounting for the protection of D is then part of the effect proof.

## Matching and differing identifiers have different costs

Let both owners observe one of k exact identifier values, and let every pair be feasible. For equality, a safe rectangle that covers two diagonal pairs (a,a) and (b,b) would also cover (a,b). Hence at least k values are necessary, and each common proof value can be one identifier that both guards compare to their own. No centralized computation of the equality test is required by this logic. Different scope incarnations that share one short string are unequal if the underlying policy distinguishes them.

Now require inequality. With m proof values, write A(c) and B(c) for the sets of first and second identifiers passing under c. Soundness gives A(c)∩B(c)=∅. Assign to identifier a the set Cₐ of proof values for which a passes the first guard. For every ordered pair a≠b there must be some c in Cₐ outside Cᵦ because b passes the second guard. Thus the Cₐ form an antichain. Conversely assign distinct incomparable Cₐ. Let the first guard require membership of c and the second require nonmembership. This accepts every differing pair under at least one c and excludes every equal pair under every c.

The largest antichain of subsets of m proof values has size `binom(m, floor(m/2))`. For the upper bound, a permutation of the m values induces a chain of prefix sets, and each such chain intersects an antichain in at most one set. A set of size j occurs in a fraction `1/binom(m,j)` of these chains. Summing those fractions gives at most one, so the number of sets is at most the largest binomial coefficient. All middle-sized subsets attain the bound. Therefore the exact minimum number of proof values for inequality is the least m with `binom(m, floor(m/2)) ≥ k`, for k≥2. This contrasts with k values for equality and concerns proof alphabet size, not storage, guard circuit size or all communication on the effect path.

## Monotone local evidence

Suppose each owner observes one Boolean evidence bit, every vector is feasible, and the legal set is upward closed under turning bits on. Require every legal vector to be admitted with some proof. The exact minimum alphabet is the number of inclusion-minimal legal sets of true bits. A product containing two distinct minimal legal vectors also contains their coordinatewise meet, since each meet coordinate is one of the two accepted coordinate values. Their meet is a strict subset of each and illegal by minimality. Thus the two vectors need different proof values. Conversely, each minimal legal set supplies one witness that requires exactly its own bits to be true and leaves the other bits free. These products cover the legal region and admit only legal vectors.

If the legal condition is at least t qualified owner facts out of n, for `0≤t≤n`, this gives exactly `binom(n,t)` proof values. The code can simply identify which t owners supply the positive checks. This is a bound for local Boolean checking against one common witness, not on the size of a threshold attestation from an independently trusted aggregate source. Such a source must establish the distinct scopes, exact effect binding and coverage for the actual predicate.

## The shared value must remain bound to actual use

If each checker can separately accept a value of its own choice, the effect sees the product of the unions of local accepted sets. That can be strictly larger than the union of products for one common value. In the equality scheme above, one guard seeing a can approve c=a and a guard seeing b can approve c=b. Combining those receipts produces a spurious approval even though both checks ran honestly. Binding to one proof identity and one exact request at the actual effect is essential. Two accurate facts from different auth or payload cuts may still be incompatible with the selected effect. [Common-cut evidence](When-owner-evidence-proves-a-common-cut.md)

The checker mechanism can move proof construction out of the protected substrate. It does not remove the need to mediate the actual effect, enforce replay and currentness rules, or establish correspondence of local observations. A useful comparison counts the shared binding mechanism as well as the remaining local checks. A proposal that adds the entire candidate tuple to trusted common observations has changed the observation profile and need not meet this alphabet bound.

**Basis and cheapest falsifier.** These are hand deductions for a finite existential proof checked by a conjunction at the actual effect. For a candidate equality check, present different exact identifiers, let each local guard approve its own proof value, and ask whether the effect accepts their combined receipts. A positive control has both guards use the very same value at the same qualified candidate. The argument does not qualify a new tool, external attestation service or native gate. No experiment or proof execution ran.
