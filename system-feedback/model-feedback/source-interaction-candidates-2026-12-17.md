---
title: IF-008 — Source interaction candidate comparison
version: 2026-12-17.1
program: ASES
layer: Research
document_type: Research Finding
status: Draft
authority: Derived
canonical_repository: ases
last_updated: 2026-12-17
---

# IF-008 — Source interaction candidate comparison

Follow-up to [IF-007](live-source-tool-panel-2026-12-17.md). Operator requested testing the candidates before deciding. Actual retained public source stores and independently verified graph artifacts, source-only Go/Python syntax parsing on external GitHub Actions. No target execution or full source indexing on TierHive. No production deployment or paid fallback. Original source/graph worker and CLI remain unchanged.

## Protocol and reproducibility

[Experiment branch and exact implementation](https://github.com/rock-solid-sites/ASES/commit/3d9888e85bd4f3e84d261fe7849282dff226e409), [successful external run 50007347547](https://github.com/rock-solid-sites/ASES/actions/runs/50007347547), [frozen protocol](source-interaction-candidates-2026-12-17/protocol.json), [deterministic output](source-interaction-candidates-2026-12-17/deterministic-results.json). All four case inputs restored from their exact verified original packet/cache receipts; graph-assisted same-question trigger packet was separately qualified in run 50006787689. Protocol digest 8d205cac4278cc824f26001c9bd8833120a43e91c44a2067303deb920e48bb2d. Candidate artifact digest sha256:bab609a5869edfc6b6b5acff05e12a32ebdc6a94fc7aabeb6d71fa44f39f5caf. Private full raw compact evidence/runner/model records: vps-bootstrap commit 04bd8c353d4e30b6625be8cb4f05c940a9f2af1a, evidence/2026-12-17-source-interaction-candidates/. The full source store remains external and retention-bound. Model-facing packet cap 16,384 serialized bytes, not equal actual bytes/tokens. Frozen substring checks require exact contiguous source support, not program entailment. Small exploratory set: three Go/Python packets from one tg revision, including lexical and graph-assisted variants, plus independent unsupported-language C control. Same-model paired independent prompts, two model families, counterbalanced order, no previous answer context; one response per cell. No statistical or universal efficiency claim.

## Deterministic outcomes

| Case | Bytes base → adaptive | Complete intersecting declarations | Frozen fact checks | Prior lines preserved |
| --- | ---: | ---: | ---: | --- |
| Trigger lexical | 14323 → 16370 | 13 → 27 | 2/6 → 4/6 | all 335 |
| Ownership graph | 16151 → 16360 | 14 → 18 | 4/4 → 4/4 | all 344 |
| Trigger graph | 16186 → 16328 | 15 → 19 | 2/6 → 2/6 | all 387 |
| scdoc C control | 6685 → 6685 | unsupported, unchanged | not scored | all 219 |

E1: preservation-first adaptive additions completed 22 extra declarations. No prior source line removed, cap respected, unsupported C and oversized declarations preserved. This is a promising additive policy, not an argument for evicting unrelated evidence. It increased actual context, and can consume headroom that could have supported other targeted retrieval. More supported facts are not automatically more model comprehension.

E2: contiguous view for PipelineLogData lines 145–152: 874 bytes versus 682-byte delta; five previously supplied lines repeated, three new lines in both. Exact eight-line definition verified. This is an explicit response mode candidate, not a bigger default packet.

E3: trace replacement experiment used verified native graph anchors (550 ownership, 508 trigger) plus Go AST static reference candidates and explicit root path/name; graph counts annotate candidate targets, not proof of resolved graph semantic edges. Budget includes edge/unknown metadata. Ownership trace: 16 candidate references, 12 recorded unresolved (list capped), retained only 43 of 344 original lines and 1/4 vs 4/4 frozen checks. Trigger trace: 17 candidate references, 12 recorded unresolved (list capped), retained only 67 of 387 original lines and 1/6 vs 2/6 checks. Unknown receiver, unsupported language and oversized definition controls passed. The trace recovered CLI entry→app method and app result type but not the wire-level handler/response branch. Post-hoc trace-specific diagnostic: both base and trace retained 6/10 chosen chain substrings, trace added the app result type but lost the spindle output type. Both lacked client.Post, current CI envelope and legacy fallback. The original trigger fact rubric also contains log fields; therefore the broad fact count alone is not a fair trace-specific completeness score. Candidate linkage uses limited static syntax, receiver declarations and package suffix matching, so cannot establish resolved Go type semantics, cross-language edges or runtime reachability. Do not present inferred candidate links as actual calls. Reject this replacement approach.

## Model results

[Original Solar Mini responses](source-interaction-candidates-2026-12-17/solar-mini.md) and [original Reflection Beam responses](source-interaction-candidates-2026-12-17/beam.md), separate from synthesis. Exact quote validator checks path and full consecutive lines, maximum 40, and matching frozen check substrings. It is stricter than merely finding the answer and cannot validate entailment. Malformed JSON is not scored; invalid citations retained. All returned inference receipts reported zero cost.

| Model | Variant | Result | Exact cited checks / exact declaration | Tokens | Seconds |
| --- | --- | --- | --- | ---: | ---: |
| beam | adaptive-adaptive | completed | 3/6 exact cited checks; 9 valid / 3 invalid citations | 17347 | 61.209 |
| beam | adaptive-base | completed | 2/6 exact cited checks; 5 valid / 4 invalid citations | 12964 | 43.743 |
| beam | trace-base | completed | 0/6 exact cited checks; 3 valid / 8 invalid citations | 15080 | 49.993 |
| beam | trace-trace | completed | 1/6 exact cited checks; 6 valid / 4 invalid citations | 12720 | 33.043 |
| beam | view-contiguous | completed | exact text: True; exact range: True | 2829 | 9.62 |
| beam | view-delta | completed | exact text: True; exact range: True | 2533 | 6.221 |
| solar-mini | adaptive-adaptive | completed | 2/6 exact cited checks; 6 valid / 6 invalid citations | 9477 | 12.93 |
| solar-mini | adaptive-base | invalid_answer_schema | not scored | 7659 | 11.823 |
| solar-mini | trace-base | completed | 2/6 exact cited checks; 8 valid / 8 invalid citations | 8622 | 5.165 |
| solar-mini | trace-trace | completed | 0/6 exact cited checks; 8 valid / 3 invalid citations | 8145 | 12.788 |
| solar-mini | view-contiguous | completed | exact text: True; exact range: False | 1243 | 1.59 |
| solar-mini | view-delta | completed | exact text: True; exact range: False | 1195 | 1.459 |

Both models reconstructed the exact text from both the short delta and contiguous view. Beam gave exact range in both; Solar gave incorrect start/end in both. Beam spent 2,533 → 2,829 reported total tokens and 6.221 → 9.620 s; Solar 1,195 → 1,243 tokens and 1.459 → 1.590 s. No accuracy or latency benefit in this simple task. Contiguous view remains a valid explicit convenience for larger/gapped definitions, not default or a demonstrated efficiency gain.

Beam adaptive cited 3/6 facts instead of 2/6, with 12,964 → 17,347 total tokens and 43.743 → 61.209 s; Solar baseline response failed strict JSON parse and adaptive cited 2/6. Do not compare an invalid answer as zero facts or infer a general model win. Some citations were rejected because they exceeded the explicit 40-line limit or had mismatched lines. This also suggests a candidate compact citation reference rather than copying full code quotes, to test separately. No new universal output format implied. Solar trace yielded 0/6 exact cited checks versus 2/6 baseline. Beam trace yielded 1/6 versus 0/6 baseline. Treat source fact loss and missing wire path as the main negative signal, not total count as semantic proof.

## Disposition

- Adaptive enclosure: advance to a bounded Go/Python holdout pilot with preservation-first cap, no eviction, exact span verification and optional disable. Consider promotion after independent-repository/longer-declaration holdout and real task/cost evaluation. Current production untouched.
- Contiguous definition: acceptable optional explicit view; delta remains default. Prior firsthand feedback justifies convenience; current short case does not demonstrate benefit. Test harder multi-gap definitions if measuring efficiency.
- Trace: reject as replacement. Retain useful explicit root and exact reference evidence as research. If revisited, separate small trace index/supplement with explicit unresolved edges from source packet, compare matched incremental budget against ordinary expansion, require correct wire handler/consumer coverage and no false semantic resolution. Do not broaden authority, add a service or build a full new graph pipeline on this evidence.

Existing owners and acceptance gates decide adoption. Candidate evaluation, not new deployment. Exact raw responses and private evidence retained. Related [Console specification](https://projektor.rock-solid-sites.com/wiki/ases-examine-source-console-integration).

## Independent repository holdout — 2026-12-17

[Holdout report, frozen protocol, deterministic results and original model responses](source-interaction-candidates-2026-12-17/holdout/README.md). Four independent public repositories; 45 additional complete intersecting declarations but only three of seven required declarations completed by preservation-first adaptive; all seven recovered by targeted expansion. Do not promote adaptive by default. Beam achieved UUID 7/7 with adaptive and targeted, 4/7 baseline; Solar did not invoke expansion. Requests prefetch improved substantive responses without improving strict citation score. Compact references reduced quote-copy burden but need validated attribution; Beam same-evidence compact 7/7 versus quote 5/7; Solar compact parseable but 0/7, quote malformed. Optional contiguous view installed, delta stays default. A failed provider continuation exposed a requirement for opaque continuation state; preserve provider-specific state privately at the operation boundary. No production default projection or private scope change. All trials terminal.
