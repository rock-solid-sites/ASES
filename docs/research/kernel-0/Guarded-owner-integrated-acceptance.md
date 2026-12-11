---
title: Guarded owner integrated acceptance record
program: EDASES
layer: Research
document_type: Verification Record
status: Experimental
authority: Derived
canonical_repository: ases
last_updated: 2026-12-11
---

# Guarded owner integrated acceptance record

The bounded owner-local Work Unit candidate has source-pinned local verification across W1–W6. The remaining programme gates are independently operated replay, the ASES-7 clean-room panel, and operator acceptance of the experimental profile. [Guarded owner model and native correspondence](./Guarded-owner-composition-and-native-handover.md)

## Exact targets

The guarded owner sources are the tested PR144 revision `dfc702969f4a16077426d0d0678f532077cbe396`, verified by Console receipt `d700eae9-94f9-4e3a-a337-b46be4f786d5`. The custody Store and gateways are the unchanged PR42 revision `27bcc552cecb8bbb456b9db3a0a77da1513b31ab`. The local bridge uses the native owner and worker files from the first revision and the built binaries from the second. [Integration registration](./guarded-owner/integration-registration.md) · [Integrated trace](./guarded-owner/evidence/integrated/trace.json)

One trusted fixture provisioned distinct, non-reused Unix routes. It verified the real worker PID and start token against the native custody record before driving offers. Worker descriptors and filesystem access are constrained by the local fixture. Boot admission under arbitrary or hostile launch plumbing, dynamic route reuse, owner filesystem rollback, whole-machine failure, cross-owner settlement and global service guarantees remain outside this assurance envelope.

## Requirement-to-evidence map

| Obligation | Pinned evidence and outcome |
| --- | --- |
| W1 one dispatch | Both focused PR42 intent and contender controls passed. In the integrated run, replay of X's launch retained one launch intent and one started identity. |
| W2 cold unknown | Both tests in the exact PR42 cold suite passed. The capture shows one native worker, unknown liveness after gateway loss and the reservation still held after refused finalization. All four source digests in the capture match PR42, including the gateway and Store files that differed from the older evidence. |
| W3 exact exit custody | The exact PR42 cold positive finalized from its actual observed exit. In the integrated run, each exit record also matched the started PID/start token before finalization, and only that job's capacity was released. |
| W4 cancellation | All eight PR42 cancellation tests passed, including lost-reply replay, refusal for already launched jobs, and the two-gateway launch/cancel order control. |
| W5 stale exclusion | The owner allowed X before replacement, denied Y before selection and denied X's fresh offer after selection. Y then wrote to the same position and X's accepted receipt remained readable. The separately verified native suite also exercises X-to-Y-to-Z and unchanged Q. |
| W6 shared decision cut | The owner accepts before a replacement ordered later and denies an old offer resolved afterward. A delayed old request survived an owner restart on its original endpoint. The integrated run's held capacity sequence was 100, 100, 50 and 0, with the first two observations straddling replacement. Replacement changed only effect authority. The exits and finalizations caused the subsequent releases. |
| Durable, nonmutating recovery | The native suite covers before-commit and after-commit interruption, historical result replay, refused startup without qualified state, and lost reply after the replacement commit. The independent trace implementation checked 41 replies and 13 durable worker effects and rejected five trace mutations. |

The integrated run binds the two tested surfaces through two real PR42-started processes. The gateway profile passes the specific fixed endpoint under the trusted fixture's custody. The worker receives no claimed route from the request. Gateway exit and owner replacement are independent decisions with observed effects on different state. This evidence qualifies the exact fixed launcher arrangement, while general enrollment and production supervision remain outside the selected profile.

## Independent solver cross-check

cvc5 1.3.3 reproduced all eleven route outcomes and all twelve composition outcomes. The first composition attempt refused the original Z3-accepted shorthand datatype declarations. The [portable SMT-LIB input](./guarded-owner/composition-standard.smt2) changes those declarations to the standard single-datatype form. The queries after the declarations are byte-identical. Z3 and cvc5 returned identical outputs for the portable input and matched the original Z3 composition output. No tool response was counted on the failed parse.

The cvc5 wheel SHA-256 is `7a41b1ef52af0c5b8b7b0a8ff670001680b758fb79fe757034dbe9fa18612659`. The [independent solver driver](./guarded-owner/replay_cvc5.py) uses incremental parsing and a five-second query limit, with a 30-second wall watchdog per file. This is independent solver evidence collected locally. It leaves the separately operated clean-room and reproducibility gates open.

## Reproduction and review

The [replay evidence](./guarded-owner/evidence/custody/) includes four zero exits, the raw test logs and the source-bound cold history. It records the frozen Cargo.lock and toolchain component hashes. Prepare the PR42 source and its lockfile dependencies in an isolated workspace. Use Rust and Cargo 1.100.1 for the captured run, compile and test offline, and point evidence directories at disposable locations. The focused calls are:

~~~sh
cargo test --offline --locked --test native_local_cold -- --test-threads=1
cargo test --offline --locked --test control launch_intent_is_one_use_durable_and_observations_are_idempotent -- --test-threads=1
cargo test --offline --locked --test control independent_begin_launch_contenders_receive_one_dispatch_capability -- --test-threads=1
cargo test --offline --locked --test native_unlaunched_cancel -- --test-threads=1
~~~

Run [integrated.py](./guarded-owner/integrated.py) with the PR42 Cargo target's debug binary directory as its only argument. Keep the native fixture's sibling sources intact. The captured integrated run lasts within its 45-second registration. The selected positions and bound results, process-identity matches and reservation sequence determine pass. Runtime PIDs and paths can vary.

The identical-input [review question](./guarded-owner/review-question.md) and [review manifest](./guarded-owner/review-inputs.sha256) define the operator-controlled ASES-7 intake. Supply the files at the same exact checkpoint to at least three eligible distinct model families in separate one-shot clean rooms. The PR42 code pin is external to the manifest and must be the same for each. Independently operated replay, panel reports with verified provenance, and final operator disposition are still pending. The work remains on the experimental checkpoint lane.

## Clean local checkpoint replay

The task independently materialized the tested file tree from commit `d852a95119eb60187594a0f3b1918c4e0656d0c4` into an empty directory on the same Cloud host. All 20 frozen review inputs and all 36 integrated-manifest files passed their digest checks. The exact PR42 gateway and controller binary hashes also matched.

Fresh depth-seven exploration and the native trace refinement summary reproduced byte for byte. The local custody bridge again produced matching replies, selected owner records, and active reservations of 100, 100, 50 and 0. Both freshly observed exit identities again matched their respective started identities. The fresh semantic result digest for the trace refinement was `21fef382c4a703cf3c0f41319702d9141a2d4c7c5c0488bc9af11ec64f04ae5b`. This is clean local replay. The independently operated replay and review panel remain pending.
