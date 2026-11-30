---
title: Releasing receipts along a partial order
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Receipt-retention-after-replacement.md
  - docs/research/kernel-0/Recovering-cancellation-without-retaining-every-attempt.md
  - docs/research/kernel-0/substrate-reduction/Irreversible-issuance.md
related_documents:
  - docs/research/kernel-0/substrate-reduction/Retained-snapshot-bindings-across-scopes.md
  - docs/research/kernel-0/substrate-reduction/Releasing-supports-after-publication.md
last_updated: 2026-12-01
---

# Releasing receipts along a partial order

A consumer that gives up exact replay for an ordered set of request keys can let the owner discard individual results without treating delayed copies as fresh. With several release chains or a partial release order, the recovered owner must still distinguish which keys were released. The exact state count for that distinction is the number of ideals in the release order.

## Decision and profile

The [single-stream release result](Receipt-retention-after-replacement.md#an-explicit-release-contract-admits-bounded-outstanding-receipts) uses a durable scalar floor. A late request behind the floor returns released and has no effect. Kernel-0 does not require a global request sequence. The question is whether a Work Unit with independent result streams can reclaim one stream's receipts while retaining exact answers for the others, and what its admission fence must preserve.

Fix a finite namespace of authenticated keys and a partial order `P` on them. The order is about consent and release: releasing key y requires releasing every predecessor x of y. It need not equal the order of appends or external effects. The reference permits explicit authenticated release of an eligible set and promises that any later request using a released key receives the same terminal released answer without new effect. Unreleased accepted keys keep exact replay, including their original request binding. A caller must receive and survive the meaning of its release if its own recovery relies on remembering the relinquishment. Downgrade to released is permitted only with the applicable authority and evidence of terminal outcomes or a declared cancellation policy.

Assume all keys in a comparison family already have accepted results, and any release ideal is reachable without changing current application state. Fix those results and the incoming replay query inputs. Retained exposure and the publication boundary for release are protected against the declared failure. Without an actual effect guard that honors release, deleting old records can allow a delayed exact request to apply again.

## Exact retained distinction

The released set `I` is an ideal: it contains all predecessors of each key it contains. Its maximal elements form an antichain, and taking all their predecessors reconstructs I. Every allowed ideal gives a different vector of future outputs on the fixed keys. For any distinct ideals, query a key in their symmetric difference. One response is released and the other is the preserved historical result. Thus at least `|J(P)|` distinguishable trusted states are necessary. A rank of the ideal suffices for this distinction. An antichain or a vector of per-chain floors can be easier to maintain. Exact unreleased payloads and results are a separate cost. The lower bound holds even when an external trusted service carries the release evidence.

For independent chains of lengths `n₁,…,nₖ`, each ideal chooses one prefix per chain, so the exact count is `∏ᵢ(nᵢ+1)`. A single chain of n keys has n+1 states. With no ordering constraints the count is 2ⁿ. More generally for a finite order of n keys with width w, partition the order into w chains by Dilworth's theorem. Prefix lengths in the chains determine the ideal. Cross-chain constraints can only remove combinations. For fixed n and w the largest possible state count is the product of `nᵢ+1` for balanced lengths summing to n. If two sizes differ by at least two, moving a key from the larger to the smaller increases the product. Independent chains of those balanced lengths attain it. [Dilworth's decomposition theorem](https://doi.org/10.2307/1969503)

These are counts of distinguishable release observations. One scalar of sufficient size could encode any of them. A scalar that records only total released volume, or the greatest key in one arbitrary linear extension, need not encode the ideal.

## A reuse-safe owner transition

Keep the current ideal and the exact results required outside it. A release request identifies a proposed closed addition under the relevant authorities and provides whatever terminal proof or prior release consent the reference requires. Validate it at the protected owner. Publish the union of old and new ideals before reclaiming detail that is now hidden. The admission and replay guard checks membership in this same selected ideal before admitting a request as fresh or looking for an unreleased outcome. The ideal may be represented by its maximal set or any checked encoding.

Compare with a reference that keeps every old result and the same release ideal. A released key always returns released, irrespective of whether the extra detail still exists. An unreleased accepted key retains its exact outcome. A duplicate or delayed release advances no authority by itself. Induct over accepted effects and releases. Recovery may continue deletion after a committed release. It may not erase unreleased results based on an unselected proposal. Reissuing any released key under an indistinguishable namespace would require a separate fence or incarnation rule.

An unresolved prerequisite x blocks release of every key above x under this contract. It does not block an unrelated eligible key whose down-set is authorized and terminal. This gives a positive independent continuation without proving global quiescence. An owner using a single total-order floor may block that continuation even though the protected release guard could take it.

**Cheapest falsifier.** Use two independent one-key streams and delete one result under valid consent. Compare two histories with the same total released count and application contents but different released streams. A shared count cannot answer both. Then deliver a delayed request for the released key. It must return released while the untouched result remains exactly replayable.

**Assurance.** The count, width bound and refinement are hand deductions for a fixed finite release relation with complete mediation and surviving release selection. Dynamic changes to that relation, indefinite progress, namespace reuse and native recovery require separate evidence. No experiment or remote proof ran.
