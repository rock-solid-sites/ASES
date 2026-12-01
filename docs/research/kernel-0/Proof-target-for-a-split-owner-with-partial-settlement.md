---
title: Proof target for a split owner with partial settlement
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Kernel-0-Evidence-Packet.md
  - docs/research/kernel-0/Proof-target-for-a-guarded-continuing-owner.md
  - docs/research/kernel-0/Composing-a-continuing-owner-with-separate-effects.md
  - docs/research/kernel-0/Selecting-a-partial-settlement-under-uncertainty.md
  - docs/research/kernel-0/Acquiring-settlement-evidence-without-losing-the-choice.md
  - docs/research/kernel-0/Choosing-one-settlement-across-overlapping-owners.md
  - docs/research/kernel-0/Publishing-through-a-common-visible-effect.md
last_updated: 2026-12-01
---

# Proof target for a split owner with partial settlement

A bounded comparison can retain one protected root decision for a compound obligation and allow its effect parts to proceed at separate owners. If the contract permits one exact later settlement, only omitted parts that could still apply need prospective closure for that selection. Retained parts can remain active where their legality and service are stable independently of the omission. This gives an effect-side proof target for the same continuing Work Unit through executor replacement.

## Reference events and commitments

Fix a continuing Work Unit with one selectively replaceable position. Other positions provide an unaffected authority control. Fix an authenticated request and one compound obligation $a$ with a finite, immutable set of named effect parts and exact bindings. Each first application is an actual protected consequence at its owner. Bind a separate future decision about which subset remains owed. The reference permits partial settlement only under declared policy and authority, and permits a specified interval of deferral while obtaining evidence. Grant a conditional completion promise when the declared custody and service assumptions hold.

| Reference event | Observable guarantee |
| --- | --- |
| Accept an obligation | At one protected choice, record the exact accepted descriptor and attributed outcome. A part can still be pending. |
| Apply a part | Perform its bound effect once under the actual owner's guard. Repeated delivery can return the retained result. |
| Select a remaining set $F$ | Choose one authorized exact set that contains every prior applied part. After the selection, all omitted parts remain unable to apply. Kept parts remain owed under their declared service conditions. |
| Report completion | Provide the allowed projection of terminal results for the selected parts. If the contract requires the full result vector, preserve an exact binding for every required part. |
| Replace the executor | Preserve the continuing descriptor, historical outcomes and active obligations. Fence use of the old bearer for fresh effects and preserve the other positions' permitted work. |

An exact replay returns its original outcome when the reference retains it. Each fresh effect requires current authorization, including an effect submitted by a former bearer. Existing state representations can carry both the stable scope and the current authority choice. The comparison encodes Work Unit, Attachment Point and Execution semantics in those distinctions. [Guarded owner reference](Proof-target-for-a-guarded-continuing-owner.md) · [Selected work with separate effects](Composing-a-continuing-owner-with-separate-effects.md)

## Sound selection for one proposed set

For a fixed candidate $F$, put a hold at each still consequential omitted route, or obtain a stable proof that it is closed. This operation is independently authorized for the exact obligation and attempt. Obtain proof of no prior application at the actual guard, covering every route for the omitted part. A hold that serializes with actual application can provide both observations at once. A pre-hold unused sample alone can become obsolete. Preserve enough information and protected control to release tentative holds consistently if the root abandons this selection.

While the root prepares the proposed choice, kept parts may apply at their own guards. They use the already accepted bindings and a protected one-use rule. The root must retain the evidence that the parts in $F$ can still complete under the chosen profile. If holds or releases change shared eligibility or custody, verify the resulting joint service conditions. The fact that one part can proceed in isolation does not discharge that obligation.

At the selection cut verify the applicable policy, exact bindings, closure and terminal non-application for every omission, and feasibility of the kept parts under the declared service assumptions. Publish the chosen set and the selection result in one protected step. Each omitted hold stays effective through its terminal disposition. A blocked precondition leaves the selected obligation unchanged. A profile that also constrains the externally visible effects of temporary holds must account for their permitted views and delay. An old hold or abort reply can be consumed only under its matching current attempt. [Whole-cancellation hold construction](Cancelling-a-compound-obligation.md) · [Exact plan criterion](Selecting-a-partial-settlement-under-uncertainty.md)

The core invariant is that each actual first application has one accepted parent and remains within its required set after selection. Before selection the original descriptor supplies the allowed parts. At selection every omitted part has had no effect and has no remaining applicable path. A kept application is legal on either side of the selection. Later deliveries consult the actual guards, and a replay of either decision preserves the exact prior disposition. Replacing the executor changes fresh admission authority and leaves accepted delivery attached to the surviving obligation. This proves the finite effect projection subject to the stated guard, custody and hold semantics.

For an omitted part with a still usable old path, absent closure or equivalent effect-side prevention, delay the old delivery until after selection and then let it apply. That is a forbidden history. Conversely the same construction needs no hold at a kept part whose use is safe regardless of the selection. Trying the two-part case with one kept application during the other part's hold distinguishes scoped closure from a design that unnecessarily blocks both. Coupled guards can require a larger protected support.

## Progress, observation and verification obligations

Selecting a good set under one history is weaker than becoming able to choose it under uncertain history. When the collector sees only persistent historical evidence, use the grounded acquisition closure and a common lawful plan for every terminal observation. When evidence operations change available choices, validate a decreasing rank through all actual outcomes, including eligible timeouts after real writes. For overlapping supports, validate a single common choice at its use cut. These checks can use derived evidence outside the protected root when the root can qualify the facts on which it relies. [Persistent acquisition](Settling-with-interdependent-owner-evidence.md) · [Bounded evidence-changing recovery](Acquiring-settlement-evidence-without-losing-the-choice.md) · [Overlapping choice](Choosing-one-settlement-across-overlapping-owners.md)

| Small comparison | Required distinction |
| --- | --- |
| Sample an omitted part as unused, deliver the old effect, then attempt selection. | The old sample cannot justify omission after application. |
| Close one omitted part while a kept part legally applies. | The accepted partial selection preserves the actual kept outcome and excludes late omitted use. |
| Lose the reply after retirement of the sole historical witness. | Exact settlement needs a further readable binding or a common legal answer under the remaining uncertainty. |
| Replace the executor after acceptance and before effect delivery. | Exact old work can continue. An unauthorized fresh request from the retired bearer fails. Another position retains its original eligibility. |
| Read one new effect and then another old effect after plan acceptance. | A reference permitting separately visible delivery can describe this history. A reference promising one atomic current view needs a common observation cut. |

The acceptance proof compares the same protected decision under immutable staging and in-place installation. An immutable staged plan needs verified custody of the selected plan and bindings. An in-place realization needs a protected observation cut or equivalent retained evidence during destructive updates. The current-view contract determines the additional proof. A lawful selection witness itself settles only which obligation survives. [Protected decisions and coherent observations](Comparing-protected-decisions-and-coherent-observations.md)

These obligations narrow the next profile decision. Specify whether the accepted reply promises settled effects or durable future work, whether and when omissions remain authorized, which exact historical replies survive, and the failure envelope for positive settlement. Those choices change both authoritative evidence and progress. The Evidence Packet leaves this effect and observation contract open. The arguments above prepare the scoped logical comparison. A formal proof or native correspondence check would still need its own matching contract and authorized execution.
