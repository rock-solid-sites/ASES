# Supporting-systems audit routes — 2026-12-11

Status: dated capability evidence from one autonomous coordination run (WNASES-64). Not a model score, ranking or controlled comparison.

## Identification
- Provider/route: `opencode-go` (existing subscription/free catalog)
- Models actually requested and recorded in the local session store:
  - `beam-contributor`, variant `high` (family `beam` in the preserved route record; zero catalog price)
  - `glm-5.3-flash`, variant `high` (exact model identity GLM; existing included OpenCode Go subscription allowance)
- Harness: OpenCode subagent sessions, read-only audit assignments, shared VPS filesystem; no provider API keys were copied.

## Task conditions
Three independent read-only audits, each in a fresh context, no peer reports:
1. Beam: audit a 216-line Python test-suite diff for a launch-journal observation seam, against the assignment, source semantics and exact-head CI.
2. GLM: audit a 681-line change across Go source, Go tests, Markdown and a CI workflow for a Console profile mechanism.
3. Beam: audit a 20-line documentation addendum mapping executed tests to a specification plan.

## Observed results

| Run | Model/variant | Elapsed | Input tokens | Output tokens | Reasoning tokens | Harness cost | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Observer test audit | `beam-contributor` high | 139.6 s | 45,332 | 1,715 | 6,268 | 0.0 | PASS, no confirmed defects |
| Console profile audit | `glm-5.3-flash` high | 181.2 s | 48,383 | 2,996 | 7,297 | 0.0 | PASS WITH LIMITATIONS, no required correction |
| Observer spec-note audit | `beam-contributor` high | 72.9 s | 68,747 | 1,579 | 3,156 | 0.0 | PASS, every claim checked |

All three sessions ended with idle outcome `succeeded`.

## Interpretation and limits
- Useful observed capability: bounded read-only source audit, exact revision/CI identity checking, and documentation-to-source claim checking.
- The recorded `cost` is the harness field and is zero for both routes; for GLM this reflects inclusion in the Go subscription, not proof of zero marginal allowance consumption. Provider settlement and remaining allowance are unknown.
- One task per model; no identical-packet comparison, no repetition and no controlled benchmark. Task difficulty and packet size differ. No comparative model ranking follows.
- The audits ran in separate fresh sessions but on a shared filesystem; clean-room isolation is instructed, not mechanically sealed.
- Model identity is the caller-recorded request in the session store; the provider's returned model is not exposed to this coordinator.
- Evidence quality under the existing registry hierarchy: single-project observation. Confidence: preliminary.

## Registry disposition
Record as positive, bounded evidence for source-audit tasks on these exact routes. Do not infer broader capability, reliability or cost behavior. Related work: WNASES-64, WNASES-63, RSRH-1; accepted outputs at chats `545bec8`/`d389a44` and ASES `ac42305`.

## Observer v0.2.0 conceptual review panel (same date)

Three distinct verified families reviewed identical frozen packet bytes (spec v0.2.0, chats `0834010`/packet `f80f8ed`) in fresh contexts with no peer reports. Actual routes read back from the local session store:

| Route | Variant | Family | Funding | Elapsed evidence | Tokens in/out/reasoning | Harness cost | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `opencode-go/beam-contributor` | high | beam | zero-price free model | report 7,590 B | 18,092 / 2,385 / 3,154 | 0.0 | Rework (scoped) |
| `opencode-go/muse-ember-1.1-free` | high | muse-ember-free | zero-price free model | report 20,861 B | 26,212 / 5,498 / 2,821 | 0.0 | Rework |
| `opencode-go/deepseek-v4.1-flash` | high | deepseek | included Go allowance | report 14,087 B | 30,419 / 4,179 / 11,520 | 0.0 | Rework |

Useful observed capability: long-context conceptual review, source/status cross-checking, and independent convergence on the same high-risk gaps. Limits: one shared question and artifact, different report lengths and depth, no repetition or controlled comparison; clean rooms were instructed but the filesystem was shared; provider settlement unknown. No model ranking follows. Evidence quality: single-project observation; confidence preliminary.
