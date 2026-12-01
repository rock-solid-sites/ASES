---
title: Composing a continuing owner with separate effects
version: 0.1.0
program: EDASES
layer: Research
document_type: Research Finding
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Kernel-0-Evidence-Packet.md
  - docs/research/kernel-0/Proof-target-for-a-guarded-continuing-owner.md
  - docs/research/kernel-0/substrate-reduction/Guarded-acceptance-and-its-observation-boundary.md
  - docs/research/kernel-0/Joining-native-owner-and-effect-evidence.md
related_documents:
  - docs/research/kernel-0/Custody-at-an-admission-closed-cut.md
  - docs/research/kernel-0/substrate-reduction/When-can-retries-reuse-the-effect-rule.md
last_updated: 2026-12-01
---

# Composing a continuing owner with separate effects

A continuing owner can authorize several later effects at one protected acceptance, then let separate owners carry them out. Replacing the initiating executor can close its fresh authority without cancelling the accepted work. This composition requires each actual effect owner to enforce the binding and at-most-once use of its part. The acceptance promises a durable obligation. Completion, when promised, needs separate terminal evidence from all affected owners.

## Decision and reference

The [bounded continuing owner](Proof-target-for-a-guarded-continuing-owner.md) models authoritative change under one protected selection. The [observation boundary comparison](substrate-reduction/Guarded-acceptance-and-its-observation-boundary.md) distinguishes completed external effects from accepted obligations. Here test a concrete event refinement for the latter, with independent effect owners and explicit semantics for executors that disappear or are replaced.

Fix a protected root owner, a stable Work Unit and position, and a finite set of possible effect owners. A reference acceptance `a` binds one complete authenticated fresh request, its issuer and the appropriate authority at that cut. It records an immutable descriptor with the exact set of required parts, their owner, target, payload and distinct logical effect identities. Each part has a specified lawful local transition. Different parts are independently observable and may complete at different times. Operations sharing a state or authority dependency use a common local guard or a separately proved support order. The reference here grants no all-at-once visibility of the delivered parts.

The reference permits these steps:

- `Accept(a)` records the exact obligation and one attributed result. No part is reported completed merely because the obligation was accepted.
- `Apply(a,i)` may perform the exact part at its actual owner once, after acceptance. Delivery of a duplicate or a lost transport reply creates no second effect. Historical observation has its own authorization.
- `Complete(a)` may report all parts complete after the required terminal outcomes hold. Its reply uses their actual immutable result bindings.
- `Replace(p)` fences fresh work from the old tenure at p. This reference preserves already accepted obligations and their histories under the continuing owner. The delivery permission inherited from a committed obligation does not admit another fresh root request.

The last premise is important. Some interfaces instead allow cancelling all unpaid future parts when tenure ends. Those interfaces require a cancellation rule at each actual effect and a different reference. A root replacement event alone cannot imply that an independently authorized part failed to occur.

## Composition

The root runs its protected fresh-admission decision under the current tenure. It selects one immutable obligation and its accepted result in the same administrative cut. Prepared but unselected descriptors have no effect authority. Availability and custody of the accepted obligation survive the declared failures. For each required owner i, delivery carries a protected proof or owner-controlled reference to the selected descriptor and the exact part binding. The proof may travel through a replaceable dispatcher. It cannot authorize another owner, payload, allocation or attempt under an unaccepted root.

At i, enforce the following guarded transition at the actual consequence, not at an earlier enqueue point:

1. Authenticate the selected root and match the intended part, owner, binding and effect identity. Establish any still-relevant local legality conditions. Accepted root work must have the independent backing and progress assumptions claimed by its contract.
2. If the identity already has a terminal result, return its exact authorized historical outcome without reapplying it. A conflicting binding cannot use that result to authorize a new effect.
3. Otherwise perform the exact local effect and associate its terminal receipt with the identity in one protected local decision, or under a proved equivalent recoverable atomicity contract. An uncertain irreversible effect is not safe to repeat on the grounds that a local row is absent.

The local receipt record must survive loss and old deliveries through the promised replay lifetime, or be replaced by an actual fence against repetition with a weaker reply contract. Each owner supplies one acceptance fact for an actual part. The root or a protected observer collects those facts. It can publish completion when it has the full vector for the frozen descriptor and can make that result acceptance one-shot if the reference requires it. A dispatcher acknowledgement and a root acceptance are insufficient for this step.

## Trace refinement and positive service

Project accepted root selections to `Accept` events and actual first part acceptances to `Apply) events. Repeated transmissions, staging, and withheld or lost replies erase. Each leaf has a selected parent by the actual binding check. Its first accepted use has the exact declared effect under its local prerequisites. The owner's state or another protected closure rule prevents a second application. Replacement changes only the selected fresh authority and leaves every accepted descriptor and result intact. A historical query cannot issue unrelated authority. Finally, a completion that consumes one bound terminal result from every required part has the exact result vector for that one parent. Induction over the observed events gives the reference trace.

The completion proof uses historical terminal facts with persistent meanings. Their acquisition can occur at different times. If a reply instead claims the owners' **current** state simultaneously still has those values, the historical vector is insufficient. Currentness needs a common cut, still-valid stability proof or compatible typed observation contract.

Every finite valid sequential acceptance has a witness continuation after executor loss if the root survives, the required backing is still available and each independently owned part and terminal delivery can complete. Boundedness of admitted parts and fair delivery are premises of the joint progress claim. Correctness of the receipts does not make an unavailable owner progress.

## Separating histories

| Change to the candidate | First misleading history |
| --- | --- |
| Approve a staging reference before selecting the obligation. | A nested owner applies a part from an unselected candidate. Recovery abandons that candidate and there is an observable effect with no accepted parent. |
| Check the old executor's current tenure for every already committed part. | Replace X after the root accepted its request but before a required part is delivered. Exact preserved work now stalls because it depends on X's continuing permission. The accepted-obligation profile permits the surviving owner to deliver the one frozen part. |
| Treat the root's result as evidence of complete delivery. | Publish acceptance and withhold one independent leaf. The accepted obligation remains real, while the reference's completion is still unavailable. |
| Retry after the sink may have performed an irreversible effect without retaining its decision. | Two histories leave the same root record, one with a local effect and a lost reply, the other with no effect. A blind retry can duplicate the first. Omitting the attempt can lose the second. |

The smallest positive comparison accepts two bound parts, retires the submitting executor, delivers one part, retries it through a surviving dispatcher, and delivers the other later. Require one attributed root acceptance, one actual effect per part, and a completion only after both actual results. A stale new request from the retired executor must still fail. These are source-level separating schedules.

**Assurance.** The mapping and counterprefixes are hand deductions. They require a trusted selected-obligation boundary and actual part-level consequence enforcement. They do not establish such primitives on a live platform, guarantee recovery of an external outcome, or solve atomic exposure across independent effect owners. No experiment or proof execution was used.
