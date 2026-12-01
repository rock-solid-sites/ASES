---
title: "Model feedback: Phoenix Grove reviewer set (deepseek-v4.1-flash-1017, mimo-v2.6-flash, glm-5.3-flash), 2026-11-29"
version: 0.1.1
program: ASES
layer: Research
document_type: Research Record
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - AI Capability Registry Specification
related_documents:
  - docs/research/kernel-0/independent-review-2026-11-29/INDEPENDENT-REVIEW-2026-11-29.md
last_updated: 2026-12-01
---

# Model Feedback: Phoenix Grove reviewer set (2026-11-29)

## Identification
- Models: `deepseek-v4.1-flash-1017`, `mimo-v2.6-flash`, `glm-5.3-flash`
- Provider: Phoenix Grove, `https://api.pgsgrove.com/v1`, Responses wire API
- Access method: Codex CLI 0.172.0, explicit `pgs2` model provider, read-only sandbox
- Configuration: reasoning effort default (none), no tools beyond file read, 480 s cap per call
- Task: single independent adversarial review of one frozen research packet

## Task categories evaluated
- [x] Adversarial review (one packet, one invocation each)
- [ ] Requirements engineering, architecture, debugging, refactoring, testing,
      documentation, planning, synthesis, orchestration, implementation, navigation

## Assessment

Scores are deliberately omitted. The sample is one task class and one invocation per
model (plus one authorised repeat), which cannot support the template's 1–5 dimensions
without inventing precision. The observations below are what the sample supports.

| Dimension | Observation |
| --- | --- |
| Correctness | All three substantive reports re-derived the key source fact from code rather than repeating the packet's analysis. None asserted a test result it had not seen. |
| Completeness | Two reports followed the fixed seven-section schema completely. The first `mimo` call emitted a 201-byte progress note and stopped. |
| Consistency | Within each report, claims were stable and traceable to file and line. |
| Robustness | All three declined to fabricate a report when the sandbox could not read the packet. That is the correct failure behaviour and the strongest single observation here. |
| Explainability | Every claim carried a source citation or an explicit uncertainty statement. |
| Efficiency | 102 s, 65 s and 117 s for 20.8 KB, 14.8 KB and 8.0 KB reports respectively. |
| Instruction adherence | All respected the no-modification, no-execution and no-identity rules. |

## Observed strengths
- Refusal to fabricate under a broken environment, in all three cases, without prompting for that behaviour specifically.
- Independent convergence on the same two cheapest discriminators without coordination.
- `mimo-v2.6-flash` supplied a requirement the other two did not (crash-consistent closure of the ingress record) and constructed the alias-survival counterexample that defeats a narrow closure claim.

## Observed weaknesses
- `mimo-v2.6-flash` produced a preamble-only output on its first call. Cause not established; the identical repeat succeeded. Treat as an unreliable-completion risk for single-shot dispatch, not as a capability limit.

## Failure modes observed
- Premature termination: one of four `mimo` calls returned a progress statement instead of a report. Evidence: private staging `runs/2026-11-29/mimo-v2.6-flash.md` (201 B).

## Context behavior
Read a ~176 KB packet selectively without reported context difficulty. No long-context stress was tested.

## Cost characteristics
Provider cost arrays for these three models are empty, consistent with subscription rather than metered billing. Not invoice-verified; no per-call usage was exposed to the controller.

## Protocol adherence
- Negative constraints respected: no file writes, no project code execution, no model-identity claims.
- No model substitution, no automatic retry, no paid fallback.
- One authorised repeat only, on operator instruction, after an incomplete output.

## Suitable tasks (evidence-backed)
- Source-grounded adversarial review of a bounded packet with a fixed output schema.
- Identifying missing premises in a conditional argument.

## Unsuitable tasks (evidence-backed)
- None established. Single-shot use where a partial output is unrecoverable is a risk for `mimo-v2.6-flash`, not a demonstrated unsuitability.

## Supporting evidence
| Evidence type | Reference | Quality |
| --- | --- | --- |
| Controlled packet, fixed schema | `wnases43-p1`, hash `61275338…4ef771` | Single run per model |
| Independent reports | private staging `runs/2026-11-29/` | Three substantive, hashes recorded |
| Failure capture | 201 B preamble, 218 KB session transcript | Preserved, not retried away |

## Confidence assessment
- Level: Preliminary
- Reviewer: opencode-controller-wnases43
- Date: 2026-11-29
- Evidence considered: one task, three models, four calls total
- Significant changes from prior assessment: none; these model IDs have no prior entry here

## Follow-up: methodology review panel — 2026-12-01

Separate workload and transport: three independent source-only lenses on [draft PR147](https://github.com/rock-solid-sites/ASES/pull/147) at `1d69504ffa73c3fd5fba1a7fbce4f8a4b37f53e8` against `8e29e0eb4a19f3448918cae76c1b2e1b30671ca7`. Phoenix Grove plan route, direct curl POST to /v1/chat/completions on GitHub Actions, exact same three model IDs as above; no Codex CLI on these runs. Each reviewer received its own single-message source packet, no tool calls or peer results, sequential independent requests in one job. This is new route evidence, not proof of a superior launcher or a separately isolated job per reviewer.

| Model | Attempt 1 input / completion tokens | Attempt 1 outcome | Attempt 2 input / completion tokens | Attempt 2 outcome |
| --- | ---: | --- | ---: | --- |
| deepseek-v4.1-flash-1017 | 32,994 / 12,000 | length; 54,896 report bytes | 33,038 / 7,467 | stop; 35,750 report bytes |
| mimo-v2.6-flash | 53,123 / 12,000 | length; no final report bytes | 53,171 / 9,603 | stop; 23,837 report bytes |
| glm-5.3-flash | 81,038 / 10,101 | stop; 18,314 report bytes | 81,082 / 5,941 | stop; 14,779 report bytes |

All six HTTP responses returned 200 and matching model IDs. Provider-reported token counts, not billed cost; exact billed amount and served builds unverified. Second attempt was operator-authorized; completion cap increased from 12,000 to 32,768 and final-report instructions changed together, so their separate causal effects are unknown. First-attempt failures and partial report were retained. The coordinator unnecessarily supplied very large source packets (GLM received full before/after files plus diff) and chose the initial output cap without evidence; do not attribute these configuration failures to intrinsic reviewer limitations. Public and private runner GET preflights had returned 403; the later working POST demonstrates reachability, not an isolated explanation of the earlier failures.

All three second-attempt reports independently hash-verified against retained receipts; all recommended conditional adoption. Coordinator compared findings against exact source: DeepSeek incorrectly described the old role list as surviving in parallel; MiMo overlooked the retained experiment-admission paragraph; GLM miscounted the changed paths (14 rather than 15). Useful findings included participant identity criterion, Console/task-view boundary, ownership and metadata omissions, exact target restoration and role/authority clarity. No model ranking or validated effectiveness estimate follows. Private raw reports, manifests, receipts and detailed disposition retained under WNRSRH-5 (runs 46568457858 and 46570100719). Public corrected draft `1f4b2e6986b863f4e4bf3c480951933e68a09cc9` remains non-operative pending adoption.

Operational lesson: apply the existing compact-prompt/task-scoped rules and working recipe, not additional generic qualification requirements. These observations concern the coordinator's actual choices and reviewer outputs, not hidden model knowledge. No further model invocation or new experiment.
