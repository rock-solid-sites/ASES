---
title: Guarded acceptance and its observation boundary
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Kernel-0-Evidence-Packet.md
  - docs/research/kernel-0/Combining-current-authority-and-historical-results.md
  - docs/research/kernel-0/substrate-reduction/Logical-completion-for-the-pair-holder.md
  - docs/research/kernel-0/substrate-reduction/Releasing-supports-after-publication.md
  - docs/research/kernel-0/substrate-reduction/Minimum-observer-pause-for-a-split-publication.md
related_documents:
  - docs/research/kernel-0/When-separate-checks-prove-one-legal-effect.md
  - docs/research/kernel-0/Recovering-an-external-effect-without-an-outcome.md
last_updated: 2026-12-01
---

# Guarded acceptance and its observation boundary

The bounded owner constructions reduce to a guarded acceptance of one exact effect and attributed result at a protected predecessor. Work Unit, Attachment Point and Execution can be projected from stable scope, position and current-tenure relations in those constructions. How far the guarded acceptance must reach depends on what a successful result claims, what observers can see as current, and which facts must survive loss.

## Candidate transition

For the modeled profiles, take a bound request `q`, a current authoritative state `s` and an exact effect and reply `(s′,r)`. A successful mutating transition has one protected acceptance event that establishes all of the following:

- The current issuer is permitted to cause this exact effect on its full support. The proof covers the relation among permission, intended target and actual effect. Independent checks need an argument that their combined observations distinguish every prohibited instance in the model.
- The effect and reply are those defined for `s,q`. Any promised current or destination observation has the required relationship to this acceptance. A denial can have an attributed reply and no data mutation.
- Any effect required to remain valid after the declared failure is bound to surviving state or other available trusted evidence. Later current uses have a reuse condition that prevents stale authorizations and old acknowledgements from becoming fresh authority.

One occurrence can establish multiple facts. The model need not assign a primitive to each fact. The [pair holder](Logical-completion-for-the-pair-holder.md) illustrates serialized protected admission followed by terminal writes and a local publication. The [Work Unit witness](../Combining-current-authority-and-historical-results.md) installs a prepared view using one protected selection. For an in-place representation, hidden intermediate updates need a proof that no successful observation crosses a partial installation. For immutable staging, all effective consumers must resolve the protected selected meaning or defer. Neither representation proves its own mediation.

A different realization can carry the same reference law. In the fixed-position Work Unit profile, the continuing identity and the current tenure have different observable futures. Selection can keep content references and outcome bindings stable while changing only current authority. A bare Work Unit identifier cannot tell which old use is still allowed. Holding the results and authority in one authoritative root may suffice, while storing them as unrelated classes does not supply currentness or recovery on its own.

## Choose the claimed cut before the primitive count

| Required observation | Sufficient route in the studied profile | Separating condition |
| --- | --- | --- |
| Current protected value with no access to raw internal fields | One guarded in-place publication or one immutable selection. | Admit a current reader during partial effect and compare two ordered observations, one new and one old. |
| An exact publication event that readers can order themselves around | Require each consequential surface to honor that event or defer while its raw state disagrees. | A read after the seal that returns an old raw field fails even when an existential cut inferred from ordinary reads would pass. |
| A late snapshot or exact old outcome | Keep the bound observation or enough surviving evidence to derive it. A protected prefix length can avoid copying append-only data. | Two histories with the same latest state require different replies for the same captured name or old key. |
| Acceptance of an obligation to perform a later independent effect | Publish the authorized retained obligation, its identity and the evidence needed for permitted delivery and recovery. Separate delivery from acceptance. | Intercept delivery after local publication. The accepted obligation exists. Actual effect completion is still unresolved. |
| Successful completion of an independently observable, externally controlled effect | Include terminal evidence from that effect and ensure every observer required to share the cut honors it. Record a reuse fence or equivalent closure at the actual consequence. | Suppress the terminal effect or expose one independently readable surface before the other. A local root or an earlier ready report cannot repair the history. |

These are different observational profiles. A caller who can query exact old outcomes cannot infer them from current authority. A caller who may hold a historical snapshot cannot use that observation as fresh permission. A later closure event does not revise what a previous exact success claimed. The [support-release result](Releasing-supports-after-publication.md) lets one protected scope reopen after publication while other retirement obligations continue, provided both interference directions are excluded.

There is a conditional lower bound behind the table. When two reachable histories produce identical trusted inputs at a proposed consequence but require different answers to the same future authorized observation, that proposed interface cannot serve both. The required distinction can come from retained information, authenticated current evidence, or a proven exclusion that rules out one history. Enlarging the untrusted payload or introducing a new primitive name supplies no such distinction. Conversely a retained field whose omission is claimed safe still needs a reconstruction or observational equivalence argument over the required successful futures, including their progress premises.

## Remaining Strategy choice

The [Evidence Packet](../Kernel-0-Evidence-Packet.md) requires authoritative change, stale-authority exclusion and continuity. It leaves open which independent external effects and current surfaces a first Kernel-0 profile will promise together, and which historical outcomes must remain exact after the declared failures. The bounded proofs support a protected owner profile first. They also show which stronger promises would invalidate that reduction.

For the next candidate comparison, pin three choices in the reference: which successful current observations share publication, whether a result asserts independent **delivery** or only **accepted obligation**, and which delayed observations must survive which losses. Then compare a guarded single selection with separate owner interfaces and require the corresponding separating histories. If the stronger external-completion profile is selected, identify the independently available logical acceptance and closure semantics before claiming adequacy. Electrical qualification supplies no answer to this choice.

**Assurance.** This is an Experimental/Derived synthesis of bounded hand arguments and pre-existing source evidence. It identifies necessary distinctions and candidate constructions for named profiles. It does not claim a unique minimal ontology, native correspondence, distributed crash recovery or a measured performance advantage. The corresponding finite trace refinements and the negative profiles are proof obligations for future formal verification.
