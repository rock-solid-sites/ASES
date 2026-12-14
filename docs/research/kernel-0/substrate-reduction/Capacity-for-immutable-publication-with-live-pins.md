---
title: Capacity for immutable publication with live pins
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Publication-without-pausing-readers.md
  - docs/research/kernel-0/substrate-reduction/Retained-prefix-snapshot-bindings.md
  - docs/research/kernel-0/Retaining-immutable-content-across-attempts.md
  - docs/research/kernel-0/Tenure-reuse-and-delayed-admission.md
last_updated: 2026-12-01
---

# Capacity for immutable publication with live pins

For a single writer that must stage its next opaque value while the current value remains available, B distinct old values pinned by readers can require B+2 whole-value slots. This bound depends on the number of live pins, even when the age of a pinned value has no bound. Safe slot reuse and safe reuse of publicly deliverable reference names are different conditions.

## Decision and profile

The [immutable observation construction](Publication-without-pausing-readers.md) lets readers keep a stable value while publication continues. The [prefix binding bound](Retained-prefix-snapshot-bindings.md) shows how prior data can sometimes be reconstructed from the current image instead. Here assume opaque indivisible values which may all differ. A slot can contain one such value. Combining data, recovering a value from outside the pool, or client-side retention changes this model.

Use one surviving protected publisher and a current selector. Before changing selection, it must stage the exact next value in this same pool. Current readers are entitled to the previous selected value during staging, independently of old reads still pending delivery. A successfully captured pin retains an immutable binding until its authorized release. Support at most B distinct reader-pinned values. New pin requests beyond the supported capacity may defer. A writer must be able to finish a valid next staging and publication even with all allowed previous pins held indefinitely. Pin acquisition and reclamation have a trusted shared ordering at the actual selector and store. The number of bytes per slot and holder crash recovery are outside this count.

## Exact storage bound in the slot profile

At any particular stage, the necessary values are the union of distinct pinned values, the selected current value and the required newly prepared value when present. Different required opaque values cannot share a slot. A value already retained can be used for another exact binding after checking equality. Consequently the maximum size of that union across reachable cuts is a lower bound on capacity.

For the unrestricted stated workload, reach B distinct pinned values, each from an older publication. Move the current selection to a different value and leave all pins held. Then stage a value different from all of them. The positive write and read claims require B+2 distinct live values before selection. In particular, B+1 slots can cover pins and current yet have no space to finish staging. Discarding the current value early violates the required observation contract. Discarding an old pinned value violates its exact historical delivery.

Conversely, a pool of B+2 slots always has a slot beyond the at most B pinned and one selected value before staging begins. The writer claims a free slot for its one preparation, fills and qualifies it, then atomically selects it at the logical publication cut. A pin can bind only the current selection, using protected acquisition that settles its retention before the writer can reclaim that value. Thus a new pin during staging can only retain the old current value, already counted in the union. After selection, reclaim an unpinned former current value when no other live use depends on it. If it was pinned, the union of pins plus new current still uses at most B+1 slots. Induction gives a spare slot for the next writer. A failed preparation does not affect the previous current selection. The argument does not require a writer to wait for a previously captured reader to finish delivery, assuming the admitted primitive actions and scheduling progress.

This proves exact B+2 capacity when the separating history is allowed. With structural content sharing, fewer indivisible slots can be sufficient, and the appropriate lower bound counts the distinguishable required information. If new value installation can be one atomic in-place operation that changes the safe current observation without separate staging, this argument for the extra stage slot no longer applies. If an external store supplies it, the value still exists outside the declared pool.

## Reclamation must honor the reference contract

A slot cannot be declared free merely because the current value moved on. Its previous live pins, in-flight deliveries and any needed retained evidence must have been discharged or isolated. Conversely, an arbitrarily old pin need not stop all new publications. Hold its slot and rotate among the spares. This trades age limits for a bound on outstanding references and a protected release rule.

An old *name* may remain deliverable after its data slot has been freed. If a delayed request carrying that name is accepted as a current pin, the slot capacity proof does not prevent an alias. One option is a nonconfusable handle bound to the live pin, with the actual guard rejecting all released handles before any slot reuse. Another is to constrain the supported interface to trusted read owners that cannot replay freed references. A finite generation number works only if old matching handles cannot still reach the guard when it wraps. The [tenure reuse argument](../Tenure-reuse-and-delayed-admission.md) supplies the same distinction between a retired allocation and an unconsumed external name.

**Cheapest falsifier.** With B old pinned values and a distinct current value, request a different successor. Hold every older reader. At B+1 slots either staging stalls or the implementation discards a promised value. With a spare slot, require a successful new publication and stable delivery of all old pins. Then separately replay a released handle after slot reuse to check reference closure. A successful capacity control does not establish the latter.

**Assurance.** The lower bound and pool construction are hand deductions for the stated slot and observation model. They do not imply B+2 dedicated physical copies for structured content, implement reclamation, guarantee native holder recovery, or prove safe unsupervised reuse of handle values.
