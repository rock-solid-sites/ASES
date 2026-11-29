---
title: Independent review of Kernel-0 transition necessity (WNASES-43)
version: 0.1.0
program: ASES
layer: Research
document_type: Independent Review Record
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Where-native-replacement-must-bind-the-execution.md
  - docs/research/astra-prelaunch-20261123/WORK-UNIT-ADEQUACY-TEST-PACKET.md
related_issues:
  - WNASES-43
  - WNASES-4
last_updated: 2026-11-29
---

# Independent review of Kernel-0 transition necessity (WNASES-43)

Three independently isolated reviewers assessed one frozen packet on whether the Work
Unit replacement contract entails origin discrimination at the effect boundary, whether a
structurally restricted transition removes that need, and whether the pinned native
implementation realizes either.

This is an evidence record. It is **not** an adopted architecture, not a determination
that origin discrimination is required, and not a proof replay. No native test was run by
any party. The three reports disagree on the fidelity classification, and that
disagreement is reported rather than resolved by vote.

## 1. Packet

- Identifier `wnases43-p1`, 15 files, 175,897 bytes.
- Hash: `61275338f6b9d0eca63fb4d3ce1881dc73072f5135ae1f28c481f211ef4ef771`, sha256 of
  `MANIFEST.txt`, which lists `sha256  bytes  path` for every file. The hash was
  re-verified independently on the execution host before the first call, and again from
  the remote object after storage.
- Pins: `rock-solid-sites/ASES@322edcdad10f93139a2569ec47f75752364e5128` (six kernel-0
  analyses, evidence packet, engine history), `...@38a61d2c28c68bb6bc43c3d0d42d2b76a575a50f`
  (W5/W6 adequacy packet), `...@2358354c86a2b15e6ddbe81480d4c783a46e5a56`
  (`native_sink.py`, `native_owner.py`, `owner_controller.py`, #98 implementation report),
  and a verbatim excerpt of the R54 historical determinism disposition.
- The packet supplies the question, stipulated definitions, three symmetric positions
  (A: origin discrimination entailed; B: restricted ingress removes the need; C: harness
  drift), the distinctions an answer must keep separate, and a fixed output schema. It
  contains no preferred outcome and no peer verdict.
- Frozen bundle and raw outputs are retained in the private staging repository
  `rock-solid-sites/wnases-43-review`; they are not published here.

## 2. Execution

| Slot | Route | Result |
| --- | --- | --- |
| `deepseek-v4.1-flash-1017` | pgs2 / Responses, read-only, 480 s cap | 20,855 B, `95dd02b1…b046b0`, 102 s |
| `mimo-v2.6-flash` (first call) | same | 201 B preamble, no report; superseded by authorised repeat |
| `mimo-v2.6-flash` (repeat 1) | same | 14,835 B, `53ef3737…91eb9f7`, 65 s |
| `glm-5.3-flash` | same | 8,047 B, `642c120d…346ea9`, 117 s |

Sequential, one process at a time, `model_provider=pgs2`, `base_url=https://api.pgsgrove.com/v1`,
`wire_api=responses`, read-only sandbox, no substitution and no automatic retry. Before
any call the provider listed all three model IDs.

Two harness failures are preserved rather than discarded:

1. A first attempt where `codex exec` read stdin as an appended prompt and blocked until
   killed. No Codex session was created, so no request reached the provider.
2. An attempt where `bubblewrap` was absent; the sandbox launcher failed before any file
   read. All three models were reached and all three declined to produce a report rather
   than fabricate one.

The `mimo-v2.6-flash` preamble was an incomplete invocation, not a verdict. The operator
authorised an explicit repeat on the identical packet and command; the first repeat
succeeded. Both outputs are retained, and the repeat is not selection among competing
verdicts because no verdict existed.

## 3. What the three agree on

1. **Observed.** The pinned guard binds epoch, selected registration, evidence pair,
   presented selector generation and content bindings, and never binds the originating
   execution. Each reviewer derived this from `owner_controller.py` and `native_sink.py`
   rather than adopting the source analysis's disposition.
2. **Proven in the stated model.** Given a reachable delayed request from the superseded
   execution and otherwise equal trustworthy inputs, no effect-boundary decision can
   satisfy both required outcomes without a distinction the authorizer can trust.
3. **Unsupported.** None found evidence of an earlier restricted-transition design that
   the fixture drifted from. The bundle contains no such source, and the R54 excerpt
   records only that the primary wording and revision were not recovered.
4. **Conditional.** A structural restriction is sufficient only with a closure argument
   the bundle does not supply. Agreement on this is agreement on the missing premise, not
   on a design.

## 4. Where they differ

**Fidelity classification.** This is the substantive split.

- `deepseek-v4.1-flash-1017` classified the case primarily as drift (C) with a genuine
  absence (A) only under a literal W5 reading, reasoning that the controller's
  normalization is a harness property and the W5/W6 question post-dates the fixture.
- `glm-5.3-flash` classified it as a genuine absence of authority information at the
  boundary and declined to assert drift in either direction.
- `mimo-v2.6-flash` classified it as predominantly (A) with an unprovable (B) component,
  and stated that the bundle contains no evidence for (C) at all.

**Necessity.** All three say "conditional", but on different load-bearing premises:
literal W5 text; a reachability premise; which history model the contract is read against.
The label agrees; the underlying assumption does not.

**Weakest sufficient state.** Proposals range from a per-position
`(current_incarnation, supersession_seq)` pair with an ingress-open flag, through a
`(W,P) → incarnation` binding captured before normalization and revalidated at the cut, to
a durable position-scoped `ingress(X,P)=closed` declaration that must be crash-consistent
with the supersession commit. The last adds a requirement the others did not state: if the
closure record is lost while an old channel survives, the structural route collapses back
into needing origin discrimination or a durable fence.

**A noted implementation fact.** One reviewer observed that `epoch` advances on content
acceptance rather than on replacement, so epoch alone cannot serve as a replacement
counter. This was read from `native_owner.py`, not from any of the packet's analyses.

## 5. What none of the reports establish

- That the pinned fixture is deployed with the superseded execution alive across
  supersession, or that it is killed. That single deployment fact decides whether the
  residual case is an authority-information deficit or an unstated operational
  requirement.
- The full envelope schema. `probe.native_envelope` is referenced by the controller but is
  not in the packet, so "the envelope has no incarnation field" rests on the exact key set
  the sink validates, which is strong but not the same as the constructor.
- Whether W5/W6 are intended for independent positions or whole-unit revocation. The
  information-bound argument covers only an explicitly independent profile, while W5
  states one `(W,P)`.
- Any test outcome. The A1–A7 PASS claims are source-reported and were not replayed.

## 6. Cheapest discriminators, named independently

1. Read whether `accept` / `_seal` in `native_owner.py` touches child or sink custody at
   the moment selection and epoch change. If it does not, the "physically unreachable"
   premise is a deployment assumption rather than a property of the pinned code.
2. Read the signature of `native_envelope`. If it already takes a process or incarnation
   argument, the erasure is caller-side and the correct classification moves toward drift;
   if it cannot, the deficit is inherent at that boundary.

Both are static source checks. Neither requires a native run, and both were proposed
without coordination between reviewers.

## 7. Disposition

- No reviewer output is an adopted architecture. The disagreement in section 4 is the
  result, not a defect to average away.
- Ownership of the source-level concern remains with WNASES-4; a pointer has been added
  there.
- The provenance question (primary historical text and revision) is unresolved and remains
  a separate reconciliation task.
- No second-stage corpus batch, benchmark, native run or provider expansion is implied by
  this record.

## 8. Limits

One task class on one frozen packet, one invocation per model except the authorised
repeat; no repeated sampling, so per-model differences are not a capability ranking. The
packet's own source analyses were written by the same research line that produced the
implementation and are not independent of it. The R54 historical evidence is a reconciled
public formulation, not the primary text.