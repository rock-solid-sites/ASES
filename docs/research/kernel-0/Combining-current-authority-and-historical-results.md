---
title: Combining current authority and historical results
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Kernel-0-Evidence-Packet.md
  - docs/research/kernel-0/Independently-replaceable-work-unit-positions.md
  - docs/research/kernel-0/Receipt-retention-after-replacement.md
  - docs/research/kernel-0/One-protected-switch-with-separate-approval.md
related_documents:
  - docs/research/kernel-0/substrate-reduction/Releasing-supports-after-publication.md
  - docs/research/kernel-0/substrate-reduction/Retained-prefix-snapshot-bindings.md
last_updated: 2026-12-01
---

# Combining current authority and historical results

A Work Unit owner can use a single protected selection to publish content, current authority and historical result bindings. A single selection need not erase independent distinctions. If the interface requires non-disruptive selective replacement and exact recovery of old outcomes, the retained evidence can have to encode both dimensions even at identical current application contents.

## Decision and bounded reference

The [Evidence Packet](Kernel-0-Evidence-Packet.md#work-unit-as-an-adequacy-constraint) requires continuity and stale-authority exclusion while leaving kernel object types open. Existing results separately bound [eligibility after selective replacement](Independently-replaceable-work-unit-positions.md) and [exact historical receipts](Receipt-retention-after-replacement.md). The open decision here is whether one kind of authoritative observation can stand in for the other, and whether their coexistence needs two protected publication primitives.

Fix a Work Unit with stable positions and a protected owner. One designated position submits append operations with authenticated tenure, request key and bound payload. Independent positions have their own current tenures and otherwise permitted fresh effects. A replacement of one position changes only that position's effective authority. An already accepted append remains historical. An exact historical query requires the original binding and may return its old ordinal after replacement. A query of an unaccepted key returns absent. A fresh mutation is a different operation and must pass current authority at actual publication. The owner and its selected state survive the declared loss. No requirement to settle an external effect whose actual outcome is unknown is included.

## Exact joint witness

Fix `m` independent positions with one original bearer each. Separately take `N` possible distinct keys at the designated append position. Choose and accept `k` of the keys in any order, each appending the same bytes, with ordinals `1,…,k`. Retire the designated tenure in every history. For each choice of ordered key list, independently choose any subset of the other `m` positions to replace. Hold the current application bytes, number of accepts and pending query inputs fixed. Other positions need not change application data before the cut. Their original bearer inputs are fixed regardless of replacement.

At the common observation cut, the old-key queries recover the ordered selection of accepted keys. Counterfactual fresh probes at the other positions recover their original-bearer eligibility mask. Every combination occurs by the independent schedule, so there are exactly

```text
2^m × N!/(N−k)!
```

distinct answer vectors for this witness family. Two different vectors disagree on at least one common future input. If all trusted recovered observations were equal there, the implementation could not guarantee both required outputs. For a fixed-length encoding the lower bound is `m + ceil(log₂(N!/(N−k)!))` bits beyond the held-fixed information. The fixed cohort mask and rank of the ordered key selection attain this count for the specified queries. If exact queries expose membership but no ordinal, replace the falling factorial by `binom(N,k)`. This result counts combined available evidence, including authentic external records that survive and remain accessible. It places no separate-record requirement on the owner.

The product uses independent reachability. If a profile couples retirement to the receipt choices or the application content already names keys, re-count only the distinct answer vectors conditional on those observations. Mandatory credential refresh on all positions also changes the fresh-probe contract. A successful exact retry supplies historical evidence about an accepted request and cannot stand in for the fresh probe of its old bearer.

## One protected selection suffices in this owner profile

Represent a selected owner view by an immutable value containing the continuing scope, the current tenure relation, the accepted content reference and the exact result relation required by the interface. These are fields of the construction. They can share an encoding, and a field already reconstructible from surviving trusted data can be derived. For fixed scope and positions, stable configuration may supply their identities without a separate authoritative runtime object at each position.

Use one protected selection of a fully prepared owner value. Selection is serialized with fresh admission and is durable for the losses claimed here. The new value and any referenced content exist and are protected from removal before selection. All authoritative observers use the selected meaning. These are explicit primitive and mediation premises. The owner, rather than the selection primitive, checks the effect and computes the new value.

| Owner transition | Guard and projection |
| --- | --- |
| Accept append | From the currently selected predecessor, require the bound issuer to be current for the position, the request key to be fresh under its scope, and the proposed effect lawful. Prepare exact successor contents and the corresponding historic result in the same new view. Select once under custody of that predecessor, then acknowledge. |
| Replace | Require the protected owner decision for that position. Install a nonconfusable new tenure at that position, preserve the content and receipt references, and leave other selectors unchanged. Reuse of a tenure value requires a fence against any still-usable old binding. |
| Observe historical result | Read one selected view, verify permission to observe and match the full original key and payload binding there. Return the historical outcome or absence. This operation cannot select new contents. |
| Observe current or submit fresh use | A current snapshot comes from one selected view. If it will authorize a later effect, check that authority at the later acceptance boundary. A snapshot of an old selector has historical meaning only. |

Induct on actual selections. An accepted append changes exactly the content and one attributed result, both at one selected predecessor. A replacement affects only the chosen tenure and preserves historical answers. A failed guard or read has no mutation. Custody prevents another operation from changing the predecessor between the relevant state check and the protected selection. Every consumer of current authority sees those same logical selections. Executor loss destroys no selected state because the owner holds the descriptors and selected values. An unselected preparation after loss can be abandoned, assuming its cleanup cannot act on selected contents. These steps reproduce the bounded reference and allow each finite valid sequential run when primitive preparation and selection can complete. No scheduler or global availability promise follows.

The trusted selection is one possible implementation of the acceptance cut. An in-place realization with closed observation and a recovery rule for its interruption envelope can use a different primitive set. If the append also claims an independent effect on another owner, the single selected view supplies no evidence that the other effect occurred. Include its actual completion in the publication support or change the acknowledged effect to an irrevocable obligation with separately specified delivery.

## Cheapest separating history

Use two independent positions and two possible old keys. Accept only one key on the dedicated stream, with identical bytes in both histories, then replace that stream's tenure. Independently replace one of the two other original bearers. Check both old keys and both fresh original-bearer probes. A history-free representation loses the first comparison. A uniform Work Unit epoch loses the second. A representation that retains both distinctions and checks actual authority can serve both from one protected selection. A positive continuation is a new append under the designated successor that leaves the earlier exact receipt intact.

**Assurance.** The product count and refinement are hand deductions for the declared bounded owner profile. They separate indispensable observations from native Work Unit, Attachment Point and Execution types. They do not establish cross-owner atomicity, arbitrary owner loss or absence of hidden durable prerequisites on a platform. No experiment or proof execution was used.
