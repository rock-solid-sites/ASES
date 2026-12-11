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

## Observer v0.3.0 revision: audit and three-family panel (same date)

Artifact: Observer specification v0.3.0 at chats `4c3e6d0` (blob `f191614e…`, 57,506 bytes). Builder: `opencode-go/glm-5.3-flash` high (GLM family). Prior read-only audit of the exact revision, then a fresh three-family clean-room panel on identical frozen packet bytes (`afbaec1`). Actual routes read back from the local session store:

| Run | Model/variant | Family | Funding | Tokens in/out/reasoning | Harness cost | Outcome |
| --- | --- | --- | --- | --- | --- | --- |
| v0.3.0 audit | `opencode-go/beam-contributor` high | beam | zero-price free model | 54,415 / 3,961 / 3,033 | 0.0 | PASS WITH LIMITATIONS, no blocking defects |
| v0.3.0 panel muse | `opencode-go/muse-ember-1.1-free` high | muse-ember-free | zero-price free model | 39,485 / 10,707 / 7,200 | 0.0 | Retain (scoped), rework before freeze |
| v0.3.0 panel hy4 | `opencode-go/hy4-flash` high | hy-flash | included Go allowance | 39,384 / 3,775 / 14,803 | 0.0 | Rework (scoped) |
| v0.3.0 panel deepseek | `opencode-go/deepseek-v4.1-flash` high | deepseek | included Go allowance | 64,361 / 11,433 / 34,966 | 0.0 | Rework (scoped) |

Useful observed capability: long-context conceptual review with independent convergence on the same authority-boundary contradictions (Observer-as-executor clause, expiry vs unresolved blockers, stop-without-terminal exit, unexecuted acceptance cases). Limits: one artifact, one shared question, no repetition or controlled comparison; clean rooms instructed but filesystem shared; provider settlement unknown. No model ranking follows. Evidence quality: single-project observation; confidence preliminary.

## PJS CodeGraph execution slice: independent review (same date)

- Artifact: PJS `codegraph-execute` slice at `5af9d2e` (Go/SQLite). Builder family: SubQ.
- Reviewer route: `opencode-go/deepseek-v4.1-flash` high, family deepseek, included Go allowance; tokens 146,124 in / 14,844 out / 43,583 reasoning; harness cost 0.0.
- Verdict: FAIL with five defects, two material: a fail-open relaunch after an unknown launch on the `absent` path, and an unreconciled evidence-controller identity at the result boundary; three lower-severity validation/hygiene defects. No hidden authority expansion found.
- Report preserved at PJS main `6e2bb75` (`docs/research/reviews/2026-12-11-codegraph-execution-slice-independent-review.md`).
- Interpretation: useful defect-finding review of code, distinct from a model verdict. Single review, no controlled comparison.

## Coordinator model-behavior note (operator report)

The operator reports that SubQ models tend to show no output for long stretches and then emit the full output at once during review, which makes live monitoring difficult. The coordinator session in this run is consistent with that report (long tool-heavy sequences with little intermediate text), but no timing was measured and no capability or reliability inference is made beyond the monitoring caveat. Recorded as operator-reported behavior under the intake rule, not as a measured comparison.

## Observer v0.4.0 revision: audit and three-family panel (same date)

Artifact: Observer specification v0.4.0 at chats `d716f170` (blob `02a436d2…`, 104,455 bytes), produced by `opencode-go/glm-5.3-flash` high. Read-only Beam audit of the exact revision, then a fresh three-family clean-room panel on identical frozen packet bytes (`2321f9a`). Actual routes read back from the local session store:

| Run | Model/variant | Family | Funding | Tokens in/out/reasoning | Harness cost | Outcome |
| --- | --- | --- | --- | --- | --- | --- |
| v0.4.0 audit | `opencode-go/beam-contributor` high | beam | zero-price free model | 58,070 / 4,752 / 5,346 | 0.0 | PASS WITH LIMITATIONS, one minor register traceability note |
| v0.4.0 panel muse | `opencode-go/muse-ember-1.1-free` high | muse-ember-free | zero-price free model | 53,518 / 10,334 / 10,175 | 0.0 | Rework (scoped) |
| v0.4.0 panel hy4 | `opencode-go/hy4-flash` high | hy-flash | included Go allowance | 50,052 / 5,190 / 12,097 | 0.0 | Rework (scoped) |
| v0.4.0 panel deepseek | `opencode-go/deepseek-v4.1-flash` high | deepseek | included Go allowance | 105,807 / 13,103 / 56,930 | 0.0 | Rework (scoped) |

Useful observed capability: sustained long-context review of a 104 KB specification with independent convergence on seam-level defects (unrealized state presented in the present tense, closure-readback writer authenticity, escalation transport, two-collector fencing, status inflation). Limits: one artifact, one shared question, no repetition or controlled comparison; clean rooms instructed but filesystem shared; provider settlement unknown. No model ranking follows. Evidence quality: single-project observation; confidence preliminary.

## PJS CodeGraph fixes: external verification and independent audit (same date)

- Fix package at PJS `125f9c97` (7 files, +212/−12) for the five defects in the DeepSeek-family review; merged to PJS main `f0116d7` with evidence.
- External Codespace at exact head (Go 1.27.3, created and deleted): `go vet` clean, `go build` ok, `go test ./...` all packages pass. `gofmt` flagged four files identically at the base commit (pre-existing, not introduced).
- Independent audit by `opencode-go/beam-contributor` high (family beam, zero price): PASS WITH LIMITATIONS, no defects violating the bounded assignment; one cosmetic repository-validator note. Tokens 38,663 in / 2,462 out / 11,569 reasoning (session readback). Harness cost 0.0.
- Evidence preserved at PJS `f0116d7` under `docs/research/reviews/2026-12-11-codegraph-fixes-*`.

## Observer v0.5.0 revision and audit (same date)

- Builder: `opencode-go/glm-5.3-flash` high, same long-running session used for v0.4.0 and v0.5.0. Cumulative session readback: 343,928 input / 63,265 output / 34,166 reasoning tokens; harness cost 0.0 (included Go allowance; remaining allowance unknown). Artifact v0.5.0 at chats `fbef4ba7` (135,304 bytes), 13 findings dispositioned (13 changed / 0 rejected, builder self-report).
- Audit of exact head: `opencode-go/beam-contributor` high (family beam, zero price), 171,464 input / 5,096 output / 7,556 reasoning tokens, harness cost 0.0, verdict PASS WITH LIMITATIONS with one minor register omission and no adjudication-defined major defect.
- Review loop stopped at the artifact's own gates: v0.5.0 §13 states the next panel requires operator decisions (input-producer exclusion, clock semantics, grant-model adoption, store/fencing, readback authentication, O15/O16/O17 adoption and related owner decisions). No further panel was run without those decisions.
- Limits: single project, no repetition or controlled comparison; provider settlement unknown. No model ranking.
