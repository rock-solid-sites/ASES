# Guarded owner review intake: corrected verification packet

Experimental follow-up to `../W6-decision-and-reply-order.md`. Retain the original review question, manifest, tests and evidence as historical inputs. The owner and worker are unchanged; do not present this packet as a production architecture or operator acceptance.

## Exact requirement clauses

Source: [Work Unit adequacy packet at 38a61d2c](https://github.com/rock-solid-sites/ASES/blob/38a61d2c28c68bb6bc43c3d0d42d2b76a575a50f/docs/research/astra-prelaunch-20261123/WORK-UNIT-ADEQUACY-TEST-PACKET.md#L68-L73).

| ID | History | What counts as evidence |
| --- | --- | --- |
| W1 | AUTHORIZED job starts one genuine native launch; call `begin_launch` again with same ID and a different launch ID | Same ID observes rather than dispatches. Different ID cannot obtain a second dispatch grant or a new intent while original active; retained job remains intact |
| W2 | Real local gateway/Child custody disappears while an owned worker may still run; reopen Store and inspect resume | Liveness remains `unknown`; no unjustified PID adoption, capacity release, automatic relaunch or fabricated exit |
| W3 | Genuine started-process and matching exit evidence recorded; interrupted/restarted gateway then exact finalization | Finalization remains possible only against matching retained evidence. Mismatch/missing exit leaves capacity held; no inferred completion |
| W4 | AUTHORIZED or RESERVED job with no launch history follows atomic `cancel-unlaunched`; replay and attempt later launch | One terminal cancellation, exact replay and no new dispatch; already launched job refuses this route |
| W5 | Attempt **same Work Unit W, same Attachment Point P, Execution X superseded by Y**: an authority change invalidates X; Y may act on continuing W/P; historical X evidence remains readable | Require a demonstrated authoritative check that accepts Y while denying *all* new X mutations after the supersession decision. If APIs cannot express it, report **NOT REPRESENTED**, not a passing test. A new job ID, an untrusted execution-supplied epoch, a process kill, or a read-only resume view alone cannot prove replacement authority |
| W6 | X attempts a mutation concurrently with the authoritative X→Y supersession; Y attempts a mutation afterward | Define two allowed serializations: (1) X mutation commits *before* supersession and then X loses authority, or (2) supersession commits first and X is refused without mutation. Y may act only after obtaining current authority. Show atomic ordering from the owner, not from transcript timestamps. Run only if a genuine authority seam exists; otherwise report missing atomic check |

## Review assignment

Use the [neutral requirements](../Kernel-0-Evidence-Packet.md), frozen original [question](review-question.md) and [manifest](review-inputs.sha256), and the revised input/evidence manifests. Compare the original checker and new bounded decision-order checker on the same traces. Independently attempt to falsify both the reference model and the evidence attribution. Separate ordinary legal-history consistency from an independently witnessed actual ordering. The early W6 claim requires the exact binding observed before selection is invoked, while the parked claim requires held ingress through the selection and negative history observation. Do not treat a missing or unsupported observation as an owner failure. Inspect the candidate cap, fault grammar, byte decoding, direct jump, complete selection frame and actual SMT mutant. Check W1–W4 against the exact PR42 source and raw evidence identified in the follow-up report, not the later alias names alone.

No new physical-clock, route-reuse, distributed-owner, power-loss or external-sink guarantee is claimed. Require source/evidence correspondence and independent review before adoption. The working ISOLATE/CONNECT/ORDER hypothesis remains unchanged.
