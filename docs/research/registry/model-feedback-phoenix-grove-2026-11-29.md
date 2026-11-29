---
title: "Model feedback: Phoenix Grove reviewer set (deepseek-v4.1-flash-1017, mimo-v2.6-flash, glm-5.3-flash), 2026-11-29"
version: 0.1.0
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
last_updated: 2026-11-29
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