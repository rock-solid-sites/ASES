---
title: Retained evidence for order queries
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/What-a-receipt-reveals.md
  - docs/research/kernel-0/substrate-reduction/Ordering-overlapping-supports.md
  - docs/research/kernel-0/substrate-reduction/Retained-snapshot-bindings-across-scopes.md
related_documents:
  - docs/research/kernel-0/When-handover-order-must-be-fixed.md
last_updated: 2026-12-01
---

# Retained evidence for order queries

When the reference permits independent effects in either order, preserving each exact local result need not preserve the actual global ordering. If a consumer is later entitled to ask which of specified pairs occurred first at the authoritative boundary, there is an exact bound on what additional history evidence must survive. The bound can be much smaller than a complete log and much larger than the information in the current image.

## Decision and profile

[Scoped receipts](../What-a-receipt-reveals.md) can omit unrelated insertion order, and the [support-order result](Ordering-overlapping-supports.md) gives conditions for existence of a common history. The present interface is stronger. A recovered owner must report **the actual order of selected pairs of accepted occurrences**, rather than give any legal order consistent with its current data. This matters when deciding whether a diagnostic query should be part of Kernel-0's authoritative guarantee.

Fix a finite set of named accepted events and a trusted partial order P on them. Assume every linear extension of P is a possible accepted history. Hold all available current contents, local ordered results and other observations fixed across the extensions. If earlier snapshots or output replies constrain actual history, include those constraints in the compared family or in the side information. Let E be the set of unordered pairs of distinct events whose exact relative order can later be queried. All future queries use the same authenticated identities. The actual acceptance events define one strict order on this family.

## Exact number of answer profiles

For each legal history orient the edges of E according to its actual order. Let `O(P,E)` be the set of such orientations. Equivalently it is the set of orientations of E whose directed edges together with P are acyclic. Necessity follows from the actual order. For sufficiency any topological sort of that union realizes the chosen answers in a legal history.

Two different orientations require different replies to a fixed query. If the same trusted recovered evidence occurs for both, an exact answer to that query is impossible. Thus the exact additional alphabet has size `|O(P,E)|`, or `ceil(log₂ |O(P,E)|)` bits for a fixed-length encoding. Store the rank of the realized orientation in a fixed enumeration for a set-theoretic upper bound. Decode any required edge without reconstructing the whole concrete schedule. Directions already forced by P add no independent information. This bound counts any available external observer or log that can answer the queries.

If P is empty, the answer profiles are precisely the acyclic orientations of the undirected query graph. For a forest, every independent edge orientation is feasible, so k queried edges need exactly k bits. For a complete graph on n events, every acyclic orientation is a strict total order: a topological sort induces the specified direction on every pair, hence is unique. The count is n factorial. Three comparisons around a triangle have six feasible orientations, since the two cycles are impossible. Pairwise possible answers cannot simply be multiplied.

For independent owner chains of lengths `n₁,…,n_d`, if every cross-owner comparison is requested then the total number of answer profiles is

```text
(Σᵢ nᵢ)! / ∏ᵢ nᵢ!
```

An order preserving local chains is a sequence of owner labels with those multiplicities. Each local chain fixes which occurrence fills each such place. Conversely all cross-owner and known local directions recover that sequence. This counts possible accepted interleavings even when authority and effects need no imposed global order.

## Why the contract matters

- If a caller only needs the local ordinal, the relative order of two commuting operations on different owners can be derived as **one legal explanation** without recovering which happened first. A sorting convention is sufficient for that weaker response.
- If a recovery or audit grant demands the actual comparison, a recomputed topological sort can silently alter history. A total-order witness retained at publication can supply the answer. Selective observed directions can also suffice when E is fixed or when other trusted evidence already fixes the rest.
- An information upper bound does not establish safe online maintenance. The owner still needs to observe actual accepted order on the queried pairs and preserve that evidence through the claimed failure. Reading several independent completion receipts may provide no observation of which effect was accepted first.
- If query entitlements may expand later and the service promises all newly entitled exact past answers, the counted E must cover those futures unless another trusted source can supply their comparisons. Hiding a past order today is compatible with that promise only if the evidence remains available for later qualified use.

**Cheapest falsifier.** Take two independent operations A and B, both successful, with the same final contents and local receipts in either order. Compare the two recovered owners on query `A earlier than B`. If the owner promises an exact answer using only those fixed inputs, the same response cannot satisfy both histories. When the order observation is optional, returning a declared unknown is a different contract.

**Assurance.** The count is a hand deduction for allowed histories and exact pair comparisons at a fixed cut. It does not establish what the native owner can observe, the cost of maintaining the encoding, or the externally authorized scope of auditing.
