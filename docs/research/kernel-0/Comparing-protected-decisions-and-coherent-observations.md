---
title: Comparing protected decisions and coherent observations
version: 0.1.0
program: ASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Kernel-0-Evidence-Packet.md
  - docs/research/kernel-0/Proof-target-for-a-guarded-continuing-owner.md
  - docs/research/kernel-0/Composing-a-continuing-owner-with-separate-effects.md
  - docs/research/kernel-0/Progress-at-a-contended-owner-selection.md
  - docs/research/kernel-0/Reading-a-current-snapshot-after-owner-separation.md
  - docs/research/kernel-0/substrate-reduction/Reading-through-an-in-place-transform.md
last_updated: 2026-12-01
---

# Comparing protected decisions and coherent observations

For the bounded continuing-owner profile, one protected selection suffices for scoped authority, a local change, an attributed result and retention under declared failures. More demanding profiles add distinct conditions. A wait-free joint read can come from coordinating what independent writers observe, while a wait-free choice among competing successors needs stronger synchronization in the standard read/write model. Actual independent consequences and crash recovery add their own evidence obligations. [Evidence Packet](Kernel-0-Evidence-Packet.md) · [Single-owner reference](Proof-target-for-a-guarded-continuing-owner.md)

## Separate three kinds of agreement

**Agreement on the selected operation.** Wait-free exact outcome for a one-shot choice among independent continuing contenders gives wait-free consensus. A protected logical selector can be taken as an explicit premise, or a progress profile can depend on a particular reachable owner. The Evidence Packet's actual requirements do not fix that choice. Different Attachment Points need no global winner merely because each position has a continuing identity. [Contended selection boundary](Progress-at-a-contended-owner-selection.md)

**Agreement on the current read.** Independently installed local values may admit one exact snapshot through the ordinary shared-register model. A qualified sampled cut can be derived from stable revisions. Writer-assisted scans can also finish despite continued interference when the full helping data are atomically installed and readable. Thus even a wait-free whole current read does not imply wait-free successor selection. The same class of read/write primitives can realize the former under the snapshot assumptions but cannot realize the latter under the two-contender stopping profile. The observations and helper claims have to be trustworthy at their specified cuts. An untrusted component can calculate a result from valid evidence only when the eventual consumer has a sufficient way to check or rely on that evidence. [Read after owner separation](Reading-a-current-snapshot-after-owner-separation.md)

**Agreement on independent application.** A choice can select an obligation while every external effect is still pending. An exact aggregate completion must be derived from bound actual outcomes, with at-most-once enforcement at the consequential owners. Adding an atomic current read of internal owners would still leave this external-result proof open. If real external surfaces must all switch together, a shared visible switch or equivalent projection is needed. The acceptance, actual effects and completion are separately testable, even if some realization uses one event for several of them. [Separate effects](Composing-a-continuing-owner-with-separate-effects.md) · [Common visible effect](Publishing-through-a-common-visible-effect.md)

## What each representation has to protect

The one-owner construction needs one current predecessor, exact authorization at the effect, and preservation of the state and attributed result required after loss. A protected immutable selection and a protected in-place publication are two realizations of this law. For a current read of an in-place transform, a witness can be sharply smaller than the old image when its layout and read contract permit decoding. If raw sampling is not coherent or the trusted phase can roll back, that argument does not discharge an actual read or recovery. If an immutable object can vanish while its reference remains selected, a valid selector alone does not deliver its data. [In-place decoding](substrate-reduction/Reading-through-an-in-place-transform.md) · [Surviving content](Surviving-content-at-handover.md)

The same authority law can support selectively replaced positions, pure reads and owned outstanding work without classifying them as independent kernel primitive types. Their observable distinctions still exist. A structural sharding proof checks which local decisions factor on reachable states, where old routes actually close, and which compound histories still cross them. Delayed exact results can be derived outside a current mutation guard from qualified surviving historical proofs. To answer historical absence, a proof needs complete coverage of feasible admission lineage. For a live permission, evidence must bind the actual decision cut instead. [Owner separation](Separating-a-live-continuing-owner.md) · [No-acceptance coverage](Proving-no-acceptance-across-owner-replacement.md) · [Eligibility samples](Sampling-eligibility-at-separate-owners.md)

## Proof comparison with separating controls

| Candidate claim | Evidence at the modeled boundary | Small distinguishing history |
| --- | --- | --- |
| Replacing one Execution protects current state and leaves accepted work reachable | Continuing scope, fresh authority, preserved old accepted binding and actual stale-route closure | Replace one position after its old acceptance. Replay that exact result, reject another stale fresh attempt, and allow work at an untouched position. |
| A protected read has one current cut | A qualified selected view, reconstructible in-place witness, or a snapshot algorithm whose own coherence proof matches the profile | Interleave two owner writes so an unrestricted point collector can prepare the same report from histories with disjoint possible full outputs. |
| An accepted external obligation eventually completes | Exact frozen descriptor, qualified delivery and terminal custody from each required actual effect, plus the chosen availability premises | Stop an effect owner after accept. Distinguish a lost acknowledgement after application from an unchanged owner, then test whether any new route can duplicate that effect. |
| One protected choice makes progress under independent stopping | Explicit allowed outages and a continuing participant's access to the exact selected result | Race two distinct eligible successors, stop the first contender after each possible selected or staged boundary, and require a stable admissible result from the second. |
| A protected phase survives destructive writes | Actual write evidence, the selected publication cut, and reconstructible old or new observations specified for this cut | Overwrite the first destination of a reversible swap and place a current read before publication. Keep the same raw values while varying the erased field. |

Choosing stronger promises in one row does not silently add promises in the others. Compare candidate state and trusted premises against the exact selected rows. A proof can keep untrusted planning, event acquisition and observational decoding outside the guarded transition where their outputs are independently justified. Any external fact used to change authoritative state still needs its scope and validity under the declared logical boundary.

**Disposition.** The one-owner comparison can remain the baseline with explicit failure assumptions. The current-read, external-effect, migration and contention profiles provide independent extension obligations and discriminating controls. The research derives consequences of selecting those profiles, with no claim that all belong in the first Kernel-0 implementation.

**Basis and limits.** This combines the linked hand proofs and uses the standard wait-free hierarchy and snapshot construction at their stated interfaces. The non-implication compares synchronization power within the shared read/write model, not hardware capability, process slots, or a native connector. No proof tool, experiment or implementation was executed.
