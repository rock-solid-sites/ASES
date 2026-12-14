---
title: Using retained cuts to answer order queries
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Retained-evidence-for-order-queries.md
  - docs/research/kernel-0/substrate-reduction/Retained-snapshot-bindings-across-scopes.md
  - docs/research/kernel-0/Checking-coherent-cuts-across-independent-positions.md
last_updated: 2026-12-01
---

# Using retained cuts to answer order queries

An exact retained snapshot cut can certify that every included occurrence happened before every excluded occurrence. Several such cuts can replace part of a global order log. For a fixed actual history and known query pairs, choosing the fewest candidate cuts is an interval hitting problem. This requires exact membership evidence, not a snapshot whose value could describe several different cuts.

## Decision and profile

The [order-query bound](Retained-evidence-for-order-queries.md) counts extra information for exact historical comparisons when no additional observation already supplies them. The [snapshot result](Retained-snapshot-bindings-across-scopes.md) treats bound snapshots as deliverable content. The question here is which actual comparisons can instead be derived from protected snapshot evidence that is already available or cheap to retain.

Fix distinct accepted occurrences, a trusted partial order P, and one actual history L extending it. Each available candidate cut is an exact prefix of L with authentic membership of occurrences, including trustworthy negative membership among the fixed accepted population. A current snapshot value that omits that distinction does not count. A reference to a version can supply exact membership if its meaning and reconstruction basis survive. A cut's position in L may be used when choosing it; the query service afterwards sees P and the selected, exact membership records. No additional global order log is available. The reference permits every history consistent with those inputs when checking whether the evidence determines an actual comparison.

## What a set of cuts determines

For each retained prefix C add edges from every occurrence in C to every occurrence outside C. These edges are sound because C is an actual prefix. Any linear extension of the augmented order is compatible with every recorded cut. For each cut the added edges force all its members to precede all its nonmembers. Thus the retained evidence determines that a occurred before b exactly when the augmented order contains a path from a to b. If neither direction has a path, either comparison can be realized by adding the desired orientation and topologically sorting. A deterministic choice of one of those sorts describes a legal history, rather than evidence of the actual one.

The retained cuts partition L into consecutive blocks. Different blocks have a separating cut, so all interblock pair orders are known. Within a block the only determined comparisons are those already known from P. A path between two members of the same block cannot use a cross-block edge, because every such edge points forward in block order and no edge can return to an earlier block. This argument also covers paths that combine P and cut edges. Both facts use the full predecessor relation of P, not only its declared direct edges.

## Minimum selected cuts for the specified query family

Omit every queried pair already comparable under P. For a remaining pair (a,b), list the boundary positions in L between its earlier and later endpoints. Retaining any available cut in that interval is necessary and sufficient for determining the pair's actual order. The resulting selection problem is to hit every interval with a candidate position.

For equal unit retention cost the following rule is optimal. Take a remaining unhit interval with smallest right endpoint. Pick its rightmost available candidate position. Remove all intervals struck at that position and repeat. If the chosen interval contains no candidate, no set of these records can serve the whole query family. To prove the rule, let an optimal completion use candidate p in the first interval. Replace p by the chosen position q, with q≥p. Every still-unhit interval containing p begins no later than p and ends no earlier than the first interval's right endpoint, and so also contains q. The replacement cannot increase the optimum and gives a standard induction. Different retention costs or an unknown future query family change the selection problem.

For instance, with actual sequence a,b,c,d and no prior comparisons, the queries (a,c) and (b,d) can share one cut after b. Queries (a,b) and (c,d) require two cuts if supplied only through this mechanism. A cut before both queried occurrences or after both cannot distinguish their order, regardless of how much other content the record holds.

**Cheapest falsifier.** Select a required pair left incomparable by P inside one retained block. Swap its required orientation by choosing the other legal linear extension. All retained memberships remain equal. If the candidate still asserts one exact comparison, it needs a separate trusted order witness. For a positive control retain a cut between those events and derive the required direction without recovering their neighbors' full order.

**Assurance.** The characterization and selection rule are hand deductions for exact authenticated prefix membership and a fixed trace and query family. They neither establish that an owner can obtain such a cut, guarantee online selection before future queries are announced, nor permit additional authority based on an old cut. No proof execution or new experiment ran.
