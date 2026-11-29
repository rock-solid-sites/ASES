---
title: When can publication leave readers running?
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Event-driven-boundary.md
  - docs/research/kernel-0/One-protected-switch-with-separate-approval.md
  - docs/research/kernel-0/Minimum-revalidation-at-commit.md
last_updated: 2026-11-29
---

# When can publication leave readers running?

A reader can overlap a write and still obtain a whole authoritative observation if it reads one immutable selected value. It needs no read-side exclusion, retry or generation under that contract. A reader assembling fields from in-place mutable storage has a different bound. If it accepts exactly when its two endpoint tags are stable and equal, the worst case requires B+1 published tags for a read allowed to span B installations.

## Eliminate read-side protection with immutable meaning

A protected holder selects one complete immutable object. Every selected object is fully installed before it can be selected. A read obtains one coherently sampled selected reference and then looks up exactly that object. The read can return the values available at the selection sample. Writers and readers need no mutual exclusion between selection and lookup if a reference's meaning and access persist for the read lifetime. The same reference may be selected again arbitrarily often. Repeated selection does not matter because it names the same immutable value each time. This specializes the prior [guarded-selection construction](../One-protected-switch-with-separate-approval.md) to independent read overlap. The selection primitive and effect authorization at the actual sink retain their own dependencies.

The immutable object can be a fixed encoding or a structurally shared immutable graph with protected root binding. It need not be an archive of all publication events. A static image alphabet of K distinct referenceable values can use K immutable names regardless of how many times publication revisits those values. This trades decoder or storage footprint for read protection. A current read may still become historical before its value is used. The selection sample suffices to return a snapshot, not to authorize a later write whose guard may change. A missing immutable object must yield unavailable where the contract allows it. A mutable address reused for a different value does not supply the claimed immutable binding.

A pause is unnecessary only at this **reader** interface. The publisher still has to bind one approved whole result to selection and prevent other protected consequences from using an unselected image. An unbounded family of dynamically introduced immutable objects and unbounded lifetime reads can require unbounded retention, safe reclamation, or bounded access. This is the actual cost of omitting reader registration in that case.

## Exact class of two-tag validations

Fix permitted read/write histories. In a read, first obtain a stable publication tag, then copy fields, then obtain a second stable tag. Allow successful return exactly when the tags are equal. A claimed whole snapshot is correct when the gathered tuple is the projection of **some published cut during that read**, respecting any stronger observation edges in the declared contract. Form the following relation over published cuts, or over the actual writer contexts used to choose tags:

> An ordered pair of endpoint cuts is hazardous if an allowed read between them can collect a tuple that is not a legal snapshot for that read.

For a fixed writer and sampling contract, the two-tag test is sound **if and only if** the endpoints of every hazardous read have different tags. If an unsafe tuple is attainable under equal endpoints, that read passes. Conversely any read that passes with an unsafe tuple supplies a hazardous pair with equal tags. For offline label assignment this is a graph coloring constraint on the undirected pairs. A self-edge rules out every tag assignment and identifies a fault in the assumptions around stable phases or in the read itself. A graph coloring only counts distinguishable tag values. If tags must be generated online, writer contexts with indistinguishable pasts must select identically, and the assignment cannot rely on future interference or the reader's private state. The scope of the reachable histories and which ones can produce a bad observation both matter.

The graph need not include every different pair of cuts. If the whole observation is one coherent field and the only values sampling can obtain are actual published values, there is nothing to validate. If observed snapshots are two bits, both (0,0) and (1,1) are committed during every allowed interval, and (0,1) is legal in the full model but never committed during the interval under examination, a mixed read can still fail the snapshot contract. Testing only membership in the global state alphabet cannot repair it.

## Sharp bounded-span result

Assume one publication order for the mutable image. A sound local busy indication becomes observable before any in-place data field may change, and the next stable tag cannot become observable before all data are installed. The marker observation itself is coherent and both stable samples surround field acquisition. Between the two stable samples a reader is permitted to span at most B completed installations. The holder and observer may delay arbitrarily within that event-count restriction.

**Sufficiency.** Use the local completed-installation index modulo B+1 as the stable tag. There cannot be equal tags for two distinct cuts within the bound. Equal tags therefore denote one interval with no installation, and each acquired field then belongs to the published state. This construction also marks the in-progress phase unavailable if reads can sample the marker during an install. This proof requires only ordinal progress, not elapsed time. An implementation enforcing the span can use a lifecycle constraint, fail-closed expiry with its own evidence, or another justified bound on intervening installations. A guessed maximum duration supplies none of these.

**Worst-case necessity for this validator.** Take B+1 consecutive stable cuts in one allowed trace, alternating the two-field images (0,0) and (1,1), with no other published image. Every two distinct cuts can be the endpoints of a read whose field acquisitions straddle a toggle. Choose an old first field and a new second field across that toggle. Neither mixed tuple is a published state anywhere in the interval. Each endpoint pair is hazardous, even with endpoint order fixed and no read of a physically torn transition. Thus each cut needs a different stable tag in that run, regardless of how tags adapt to the past. With an arbitrarily long run and unbounded read spans, every finite stable tag alphabet fails for this contract if the reader is allowed to wait, sample those fields and resume. This lower bound does not apply to readers of immutable objects, to extra trustworthy validation beyond endpoint tag equality, or to a transition family proved to forbid such splices.

The distinction between bounded epoch tags and immutable value names is practical. Suppose a mutable selected payload publishes (0,0), then (1,1), then (0,0). A reader can collect its first zero before the first transition and its second one between the transitions, then accept a repeated tag for (0,0). The sampled tag acquired exactly would be safe if the read used it to retrieve immutable bytes for that exact value. It fails when used only as an equality witness surrounding reads of mutable bytes.

## Verification and frontier

[The Lean proof](proofs/PublicationObservation.lean) checks the exact hazardous-pair criterion, modular uniqueness within the span, the injectivity consequence of all-forward hazardous pairs, and a four-cut/three-tag negative control. The alternating execution argument establishes the parametric lower bound. This is independent of any particular physical signal or retained memory cell. The existing finite RTL has no asynchronous-reader guarantee. The analysis establishes which premises can discharge that missing guarantee and which reductions are unavailable in the equal-tag class. Next test which guard, effect and invariant calculations can be eliminated by structure, using the same rule that any apparent saving must count what selection and decoding still require.
