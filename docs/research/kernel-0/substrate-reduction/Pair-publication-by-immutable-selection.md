---
title: Pair publication by protected selection of immutable values
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Report
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/substrate-reduction/Publication-without-pausing-readers.md
  - docs/research/kernel-0/substrate-reduction/Feedback-qualified-Y-storage.md
  - docs/research/kernel-0/substrate-reduction/Protected-pair-port-retirement.md
last_updated: 2026-11-30
---

# Pair publication by protected selection of immutable values

For the bounded work-pair slice, a protected immutable-value selection can remove the separate mutable Y write destination. The effect selects a name with fixed meaning instead of installing X and Y separately. This moves the main completion obligation to the actual selection, and leaves a separate data-readiness obligation wherever a consumer uses decoded wires. It applies only when there is no independently mandated Y actuator or mutable effect outside that selection.

## A one-of-four selector candidate

Use four retained select rails `S00,S01,S10,S11` at the protected selector, with four literal meanings `00,01,10,11`. A properly accepted observation captures one current name under the protected read contract. Its consumer can then decode that name with no access to mutable X or Y. This is a physical candidate for the [fixed immutable alphabet construction](Publication-without-pausing-readers.md), scoped to the two-bit pair. Other reference values and rights in this discriminator are fixed. The holder still decides the whole operation and the exact attributed outcome from the bound request and coherent predecessor. A denial changes no selector. A same-value commit keeps its name and publishes a distinct resolution under a fresh capture.

One candidate circuit uses four NAND storage cells of the [Y endpoint type](Feedback-qualified-Y-storage.md). Each drives its own actual select input at the observer-controlled closure. There are eight NAND gates for the four cells before counting drive, sensing or consumption logic. This is more storage-cell capacity than two independent bit cells. The representation trades additional literal alternatives for a single selected object at the observation boundary. For a nonstutter, park selection consumers, retire the old actual select rail and receipt, then install and acknowledge the new actual rail at the protected selector. Leave the empty interval unavailable. Do not reopen an unbound decoder just because a rail at its storage producer changed. A one-shot protected publication accepts exactly the requested name from the installed selection and its bound outcome. Old will not become eligible again except through a new authorized selection. Any later read takes one protected copy of the active name under its own grant or another justified effect cut.

**Event-model argument.** Initialization gives one selected name and a settled observable output. Given the exclusive handoff, the only transition with a publishable new name installs the chosen rail after consequential retirement of the prior rail. During the empty interval no protected read can accept. Once accepted, an immutable name cannot decode as a different pair because of a later update. Therefore the projection across publications matches the pinned reference pair outcomes. For any finite sequence of offers, actual release and install can be delivered finitely, including when a requester drops after protected capture. A snapshot that already captured a name needs no hold on its source rail for later decoding if the value name and access remain fixed. A request for current use outside the capture cut still needs appropriate validation, particularly if the captured value later recurs.

### Distinguish true removal from a moved path

- If the accepted effect and recorded observation are the exact selected name and its fixed meaning, there is no separate place tasked with retaining mutable Y. Any passive Y LED, computed field or display can change later without blocking that effect. The two-bit Shannon information requirement remains in the selection. A memoryless Y leaf after every old command has returned to indistinguishable idle cannot provide the contracted differing read outcomes unless something else retains the name or value.
- If the protected port instead presents live independently decoded wires, the Y decoder can lag even after successful selection. For instance X uses `S10 ∨ S11` and Y uses `S01 ∨ S11`. In `00→11`, X can present `1` first and Y still present `0`. A raw acceptance before decoder readiness recreates the mixed pair. Either return the captured name or delay that acceptance to its own actual data-ready cut. For a later separated copy of the accepted name the decoded fields retain one meaning. The decoder's data wires must still become observable coherently when used.
- If a selected shape also authorizes an independent real actuator for Y, an immutable description of its target does not establish that actuator's effect. The Y actuator must be covered by its own completion certificate or guarded from any claim that it already happened. The pin-level candidate remains relevant under this stronger interpretation.
- A continuous retained output command could also drive a passive observer directly with the true Y value, without a downstream self-retaining cell. That moves retention to the protected source of the continuously held value. It still needs event binding and real destination settlement for whichever wires the current port uses. Release to a common idle value would lose the retained state.

## Two discriminating schedules

First hold the Y decoder behind X during `00→11`. A consumer that commits only the actual new protected name may proceed. A decoder-based consumer cannot assert a whole pair until Y readiness there. Compare a captured name decoded after the next write to a read of the still-live split decoder. The former preserves the earlier cut's meaning, the latter can take a mixed pair. Test positive reuse of the same selected name together with two different captured occurrences. A repeated name is safe as a value reference. It cannot stand in for a fresh commit or read token.

Second delay retirement of the `00` rail at the actual selector, with the new `11` offered. A source-only handoff can expose overlapping enable or a stale selection even when a later settled snapshot looks right. The old rail's receiver-side closure, an equivalent protected switch, or an acceptance condition with independently proven phase correctness is needed. A negative that merely slows an unobserved output cannot falsify name-level publication unless the delayed output was made consequential.

**Assurance and status.** The storage mapping and refinement are conditional choices for the bounded slice. They characterize when an assumption about a separately installed Y is removable. There is no measured area, completed selector netlist, device qualification, or claim of universality across other Kernel-0 effects. The first setup can compare the declared behavior contracts without executing a physical test. Any realized selector or decoder discriminator still needs exact implementation and admission.
