---
title: Can native history observation be separated from owner maintenance?
version: 0.2.0
program: ASES
layer: Research
document_type: Source Analysis
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Can-a-rejected-retry-settle-an-old-effect.md
  - docs/research/kernel-0/Verifying-the-effects-attributed-to-a-rejection.md
  - docs/research/kernel-0/Native-owner-selection-rollback-result.md
last_updated: 2026-11-29
---

# Can native history observation be separated from owner maintenance?

The existing privileged reconciliation command is a candidate maintenance route if historical query is made read-only. It covers a narrow final-event case and refuses while the live writer holds its guard. Separating the operations can preserve the request-wide frame, but a design that also promises settlement while the writer stays live must choose a different maintenance boundary. This conclusion uses the pinned native source and existing run-10 evidence. [Bounded reconciliation report](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-ii-native-publication-reconcile/REPORT.md) · [Request-wide attribution](Verifying-the-effects-attributed-to-a-rejection.md)

## Three facts supplied by different paths

| Path in the pinned composition | What its evidence establishes | What it can change |
| --- | --- | --- |
| Managed status snapshot | A local snapshot under the live sink mutex. It can include a locally derived cut and earlier protocol exchanges. The GET handler does not freshly check that cut with the witness. | The handler calls the snapshot projection and carries no F3 settlement. |
| Exact retry through the live writer | Given a fresh valid check of the current full cut, the F4 branch can return the old accepted event. The enclosing owner wrapper can separately attempt F3 settlement whenever an indexed request is named. | It avoids a new append on replay. The enclosing call can select a new F3 record, including in the observed R1. |
| Privileged detached reconciliation | Pins a unique final event, the protected attachment and either the full witnessed cut or its exact predecessor. It may advance the witness to the retained final event and then confirm and settle. | It can publish a witness cut and select F3 changes. It first needs the exclusive writer guard. The reserved-event variant records a protected local observation before reusing the settlement path. |

The GET path is not an equivalent replacement for a fresh historical receipt. The explicit operation named local observation is not read-only: when its stricter checks match a recorded reservation and a real final event, it can select `local`, publish and settle. These distinctions are visible directly in the dispatch and source, regardless of the spelling of the operations. [GET dispatch](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-i-sol-integration/evidence/sources/receipt/research/phase-i-t18-sink-order-20261103/managed-revocation/managed_sink.py#L190-L207) · [Live retry and settlement](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-ii-native-ownership/native_sink.py#L239-L262) · [Detached dispatch and confirmation](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-ii-native-publication-reconcile/reconcile.py#L414-L566)

## A fresh read still needs a scoped interface

The imported F4 witness offers fresh cut checks and witness-changing operations through the same handler and protected endpoint. The native Unix adapter requires a private parent and restricts the socket to its owner. It preserves those handlers without assigning different permissions to individual routes. Giving a new observer direct access to that endpoint would therefore also grant the transport access needed for publication. The common root value and echoed nonce identify and bind the exchange within the trusted route. They do not establish a distinct read-only role.

A narrowly authorized history operation can instead use a trusted mediator that exposes only the historical projection. The mediator must bind the exact journal evidence and make its own fresh check through the protected witness path. It should retain the existing boundary around witness publication and selected owner state. If it exports a receipt to a separate verifier, specify whether the verifier trusts the mediator directly or has independently verifiable evidence. Echoed fields from the existing socket exchange do not form a transferable attestation.

The F4 witness also appends a protocol-log entry on each POST, including a fresh check. The local F4 sink records the exchange in its diagnostic log as well. A frame covering selected authority, journal, publication revision and custody can admit those diagnostics explicitly. A promise that covers all observable witness state would need a different treatment of the exposed protocol log. The existing managed status GET obtains neither this fresh witness evidence nor mutation authority by reading the local snapshot. [Witness dispatch and diagnostics](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-i-sol-integration/evidence/sources/receipt/research/phase-i-t18-sink-order-20261103/published-cut/cut_sink.py#L35-L78) · [Sink exchange log](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-i-sol-integration/evidence/sources/receipt/research/phase-i-t18-sink-order-20261103/published-cut/cut_sink.py#L101-L117) · [Private Unix transport](https://github.com/rock-solid-sites/ASES/blob/2358354c/docs/research/phase-ii-native-ownership/unix_transport.py#L48-L81)

## The availability discriminator

Run-10 observed `refused-writer-guard-busy` while the original sink held the writer guard. After stopping the sink, the same bounded repair published and settled one retained effect without appending another one. It also observed a cut where publication was confirmed and F3 remained local, then an explicit repair completed with no additional witness CAS. R1 from the separately admitted rollback matrix exercised settlement of a verified old effect during an exact retry served by a live sink. Both sets of observations can be retained. Neither supplies an authenticated independent live maintenance API. [Run-10 results](https://github.com/rock-solid-sites/ASES/blob/0bd51a34700164a5eb77efe98158fa37d1a74e23/docs/research/phase-ii-native-publication-reconcile/REPORT.md) · [R1](Native-owner-selection-rollback-result.md)

If maintenance may wait for exclusive detached access, separating an observation-only operation from that existing authorized route can meet the scoped frame. The detached route's stricter final-event and attachment requirements must be carried into the consumer promise. If a pending F3 effect must settle while the writer remains live, the observed busy refusal rules out relying on the detached route alone. A candidate can instead make maintenance a separately authorized operation inside the live writer's ordering boundary. Its protected conditions would identify the exact old event, bind its current retained evidence, and authorize changing the selected owner's pending state. A live maintenance operation should establish its own progress assumptions. Making historical queries read-only removes an implicit source of settlement, and can leave fresh submissions blocked forever if maintenance is never served.

## Recommendation for this research profile

Where historical status is promised as an observation, keep it observational at the selected owner. Use explicit, independently authorized maintenance for any change that can unblock disposition or future admissions. Reuse the detached reconciler only for its bounded effect and availability contract. A consumer requiring live settlement would need the live owner route above or an equivalent mechanism. For read-write compound operations, document both their receipt and settlement authority explicitly. The pinned source and prior captures leave eventless reservations and W5/W6 outside this repair class.

The [Lean proof](proofs/ObservationMaintenanceSplit.lean) checks that observations preserve selected state, that repair needs affirmative authority and evidence, and that offline-only repair cannot discharge the live-writer example. It is an abstract distinction, not correspondence of a new route. No conflict-at-settlement experiment or new recovery run was performed.
