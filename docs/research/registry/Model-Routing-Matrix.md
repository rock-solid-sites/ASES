---
title: Model Routing Matrix
program: EDASES
layer: Research
document_type: Registry
status: Active
authority: Derived
canonical_repository: edases

depends_on:
  - AI Capability Registry Specification

consumed_by: []

related_documents:
  - Model Feedback (per-model registry entries)
  - skills/current/agent-launch/SKILL.md
  - skills/current/review-launch/SKILL.md

supersedes: []
last_updated: 2026-11-28
---

# Model Routing Matrix — DIMENSIONED

> **Active derived capability-tracking register; historical evidence snapshot (August 2026).** Operator clarification, 2026-11-24: this matrix is intended to accumulate qualitative, multidimensional capability observations for appropriate job routing, not provide a definitive benchmark or guaranteed selection guide. Profiles and judgments often synthesize multiple sessions; retain cumulative assessments and their supporting evidence, including uncertainty and counterexamples. New incidents supplement or qualify that evidence rather than erase it. Use task fit, review style, demonstrated strengths and weaknesses, reliability and cost observations as tentative routing inputs; distinguish model capability from route/harness behavior, and assess transfer to changed versions and task conditions explicitly. The dated table, provider/cost labels, historical fallback and maintenance instructions below are not live catalog, current operating procedure or authorization. Current dispatch authority remains the [agent-launch skill](../../../skills/current/agent-launch/SKILL.md) and [review-launch skill](../../../skills/current/review-launch/SKILL.md); no old Luna/fallback recommendation overrides these. The recorded xAI/Grok exclusion remains in current launch policy. Maintain capability tracking by adding dated, attributable observations and cumulative synthesis when warranted, rather than replacing the evidence with vendor claims or an isolated result. See [capability observation and failure attribution history](../../historical/Capability%20Observation%20and%20Failure%20Attribution%20History.md). The [original source snapshot](https://github.com/rock-solid-sites/ASES/blob/19b38545d88bac8bc072ef9547d1dbd97e050f3b/docs/research/registry/Model-Routing-Matrix.md) preserves original metadata and body. The local active research status does not establish upstream EDASES currency or current model assessments.

**Local relationship correction (2026-11-27):** The earlier `consumed_by` entries named the retired session-start and session-end adapters. They described the August implementation, not present consumers. The current launch skills are related governing procedures, not evidence that they consume this registry. The original metadata remains in the pinned historical snapshot above. The following dated profiles and routing/maintenance text are preserved research evidence, not launch instructions.

**Incremental capability observations (operator feedback, 2026-11-27; captured 2026-11-28):** The operator reports that DeepSeek V4.1 Flash has generally outperformed Luna agents in their work. Exact task matching, route/build settings, metrics and sample counts were not supplied with this cumulative qualitative assessment; confidence is preliminary for any generalized comparative claim. Preserve the observation without substituting the older V4 Flash or GPT-5.6 Luna profile as its exact identity. Sol versus full GLM-5.3 has not been established by a matched research comparison; GLM-5.3 and GLM-5.3 Flash evidence must remain separate. The operator flags same-family preference as a potential bias in model assessment; use independent cross-family evidence and blinded assessment where practical, not an assumed capability hierarchy. [Astra's scoped research evidence](model-feedback-astra-kernel-0-2026-11-27.md) demonstrates its capability, not comparative superiority. No benchmark score, usage entitlement or dispatch authorization follows. The earlier operator discussion is retained privately; this is a sanitized qualitative evidence delta, not a rewrite of the August profiles.

**Incremental capability observation (2026-11-28, preliminary):** [Gemini 4 Hydrogen / Antigravity CLI evidence](model-feedback-gemini-4-hydrogen-2026-11-28.md). Operator-executed Windows free-plan route. Low and XHigh answered the same reuse question with similar substantive limitations; XHigh reported 8,464 thinking tokens versus Low's 267 (31.7x) and 44.94s versus 5.19s, with different output formats and no independent grading. No evidence of additional quality from higher effort, no general ranking or established reviewer competence. Headless invocation and explicit invalid-model/timeout error reporting are harness observations, not intrinsic model capabilities. Operator selects Low provisionally for real independent reviews, subject to existing launch authority; capacity, VPS dispatch and subscription compliance remain unverified. See ASES-13/14.

**Date:** 2026-08-06
**Source:** evidence-gathering draft #190 — sessions documented in issues #128-#153, #173, #144/#145/#154 design rounds, existing model-feedback docs, docs/project-completion-report-crosslink-model-agnostic.md, model-discipline.md.
**Convention:** rows = models; columns = routing dimensions. This matrix captures QUALITATIVE differences (review style/lens, strengths, blind spots, failure modes, cost) for routing decisions. Evidence refs per cell.

---

## Per-Model Profiles

### opencode-go/deepseek-v4-flash (paid)
| Dimension | Value |
|---|---|
| Review Style / Lens | Evidence-first investigator: controlled repro, file:line citations, verification tables (#144/#145); zero-context planning grounded in on-disk verification (#361/#365) |
| Strengths by task-type | Deep source/mechanism investigation (#144), binary/byte-level engineering (#145), fork/plugin implementation with verification (#138/#173), research/web tasks (operator rule #147), documentation (#140), zero-context planning/remediation-planning (#361 B1-B6 plan, #365 C1-C4 revision), large-document synthesis (#373 865-line synthesis of 7 one-shot reviews) |
| Blind spots | None observed while working; the failure is availability not cognition |
| Failure modes | SILENT PROVIDER HANG: non-SSE body bypasses chunkTimeout -> last stream never returns, zero ERROR, flags lie RUNNING, 10h+ stall (#138 10.5h, #142 10.9h; root cause #144) |
| Token cost profile | LOW (preferred for research/web per operator #147) |
| Confidence + evidence | Moderate-High; 9 sessions, 2 hangs. Evidence: #138/#142/#144/#145/#173/#361/#365/#373/#147 |

### opencode-go/gpt-5.6-luna (paid)
| Dimension | Value |
|---|---|
| Review Style / Lens | SYSTEMS/DURABILITY: lifecycle safety, state-machine invariants, leases, idempotency, races; conditional verdicts with named preconditions (#136/#150); concise MUST-FIX/SHOULD-CONSIDER/NITS taxonomy on plan reviews (#358) |
| Strengths by task-type | Adversarial review of safety/state-machine designs (#136), fragile-patch code review (#150), design re-review rounds (#177), final audit/sign-off, plan adversarial review rounds (#358/#362), open-ended architectural review with decisive cost/benefit-aware proposal (#368: versioned distribution source, Option B) |
| Blind spots | Leaves ship/no-ship to operator (conditional verdicts); overkill for cheap research |
| Failure modes | None observed (not stress-tested for hang class) |
| Token cost profile | HIGHER — operator reserves for high-value work (#147) |
| Confidence + evidence | Moderate-High; 6 sessions, 0 failures. Evidence: #136/#150/#177/#358/#362/#368/#147 |

### opencode/big-pickle (Zen free)
| Dimension | Value |
|---|---|
| Review Style / Lens | BREADTH + ADVERSARIAL + LIVE-SYSTEM: verifies claims against running system; systemic/race/security thinking (#130/#137); independently RE-VERIFIES every drift claim before reviewing (#359); source-level adversarial reading (#363) |
| Strengths by task-type | Deep adversarial review with live verification (#137 -> found #138 bug; #359 re-verified every drift claim; #363 M1 found the CRITICAL init-mechanics bug in fork source that broke plan step-5 — the single most valuable catch of the whole wave), permission/policy review with exact scoping (#130), design review rounds (#178/#184), root-cause hunting, self-recheck APPROVED with 3 SHOULD-CONSIDER (#366), open-ended architecture with three-class artifact locus Option D — most concrete proposal (#371) |
| Blind spots | Scope containment: drifts into adjacent/forbidden territory when task is open-ended (#149) |
| Failure modes | SCOPE DRIFT into security-sensitive territory (fork internals + identity-override exploration), agent killed (#149) |
| Token cost profile | HIGH for a free model (very long verdicts) but free tier = zero cash |
| Confidence + evidence | High; 9 sessions, 1 aborted. Evidence: #130/#137/#149/#178/#184/#359/#363/#366/#371 |

### opencode/ling-3.0-flash-free (Zen free)
| Dimension | Value |
|---|---|
| Review Style / Lens | FAST CONVERGENT: quick structured verdicts, category-driven, conservative on mutation risk (#128/#151) |
| Strengths by task-type | Fast independent reviews (3-min patch review #151), permission/policy allowlist review (#128), cheap triage on free tier |
| Blind spots | Terse — thin verdict detail (#151), not for deep edge-case hunting (#151 vs #150 depth) |
| Failure modes | #131 empty verdict (issue closed with no comments) — minor reliability blip, not classified hang |
| Token cost profile | LOW (terse, fast, free tier) |
| Confidence + evidence | Moderate; 2 completed sessions + 1 empty. Evidence: #128/#151/#131 |

### opencode/laguna-s-2.1-free (Zen free)
| Dimension | Value |
|---|---|
| Review Style / Lens | CAREFUL-WHEN-WORKING: precise severity-rated reviews (#152) — but availability is the binding constraint |
| Strengths by task-type | Structured focus-question reviews (#152), severity-rated edge-case analysis |
| Blind spots | None cognitive; availability dominates |
| Failure modes | SILENT PROVIDER HANG (not rate limit): outgoing stream never returns, zero ERROR, went undetected until log check (#129); historical rate limits July 23-26 (#140) |
| Token cost profile | LOW (free tier) but dispatch-slot waste when hung |
| Confidence + evidence | Moderate; 2 sessions (1 hang, 1 success) + historical. Evidence: #129/#152/#140 |

### opencode/nemotron-3-ultra-free (Zen free)
| Dimension | Value |
|---|---|
| Review Style / Lens | BROAD-CATEGORY, LESS CONSERVATIVE: enumerated 8 tool categories including mutation-capable tools others rejected (#132) |
| Strengths by task-type | Fast breadth review; free-tier tasks needing high completion probability (was RELIABLE BACKUP reviewer when primary hung #129 -> #132, but see failure modes) |
| Blind spots | Security precision: recommended find/awk/sed/less/curl -I (all rejected in final spec #127) |
| Failure modes | **2/2 FAILURES on 2026-08-14** — 'Streaming response failed: [502] Upstream error from Nvidia: Internal server error' (free-tier Nvidia endpoint unavailable; agents pp3g-Iwzk + pp3g-klf4, no verdict delivered, #360). Do NOT use free-tier Nemotron for deadline-critical reviews. |
| Token cost profile | LOW (fast, free) |
| Confidence + evidence | Downgraded: Emerging-Moderate on 1/1 success (#132), but 2/2 free-tier failures (#360) make it unreliable for deadline-critical work. Evidence: #132/#127/#360 |

### opencode-go/hy3 (paid)
| Dimension | Value |
|---|---|
| Review Style / Lens | NOVEL EDGE-CASES + SOURCE RE-DERIVATION: finds failure modes others miss; does not trust change-logs, re-verifies from source (#153/#176/#182) |
| Strengths by task-type | Edge-case hunting in designs/patches (#153 F2/F4, #176 B2, #182 V1-V5), source-level verification of design claims (#182 ~20 citations), parallel implementation (existing doc), design-review r1 role (#154 rounds) |
| Blind spots | Findings sometimes implementation-level rather than architectural (V1-V5 are patch-code issues) — may frustrate design authors |
| Failure modes | Syntax error in container.rs refactor (existing doc, recovered); none in review sessions |
| Token cost profile | Moderate (paid tier; deep source verification is token-heavy) |
| Confidence + evidence | High; implementation doc + 3 review sessions. Evidence: existing doc + #153/#176/#182 |

### opencode/mimo-v2.5-free (Zen) / opencode-go/mimo-v2.5 (paid)
| Dimension | Value |
|---|---|
| Review Style / Lens | STRUCTURED PASS-VERDICT RE-REVIEWER: findings-by-finding verification with section citations (#183); concrete-design-proposal strength (#364) |
| Strengths by task-type | Design re-review PASS/CONDITIONAL gates (#183), fast second opinion, structured verification tables, remediation review with concrete design proposals (#364: proposed the 3-state enforcement state machine + git-only atomicity for B3/B5 blockers) |
| Blind spots | Verification depth SHALLOWER than hy3: PASSed a design hy3 found 5 compile-level blockers in (V1-V5) — #183 vs #182 divergence |
| Failure modes | Verification-depth false-negative (missed compile-level defects), not a system failure |
| Token cost profile | LOW-Moderate (free variant observed) |
| Confidence + evidence | Emerging (2 sessions). Evidence: #183/#364 + #182 comparison |

### google-vertex/gemini-3.1-pro-preview (paid)
| Dimension | Value |
|---|---|
| Review Style / Lens | COMPREHENSIVE ARCHITECTURAL AUDITOR: deep code inspection, 6-category check, severity/evidence matrix (existing doc + project-completion-report) |
| Strengths by task-type | Final architectural audit/sign-off, deep security/correctness inspection, cross-cutting verification |
| Blind spots | Verbose; minor nits not always flagged separately |
| Failure modes | TIMEOUT on 2 of 2 audit attempts (2-min and 3-min limits) — needs >=3 min budget |
| Token cost profile | HIGH (comprehensive audit, paid Vertex) |
| Confidence + evidence | High; 2 independent records (existing doc + project-completion-report). Evidence: both |

### cohere/north-mini-code-1-0 (Cohere)
| Dimension | Value |
|---|---|
| Review Style / Lens | EXTREMELY CONCISE VERIFIER: zero fluff, zero false positives, PASS/FAIL only (existing doc + project-completion-report) |
| Strengths by task-type | Implementation verification, regression detection, pattern compliance, fast triage/CI gates, adversarial-consensus partner |
| Blind spots | No design critique, no improvement suggestions, no complex system reasoning |
| Failure modes | None observed |
| Token cost profile | VERY LOW (fastest reviewer, ~30s) |
| Confidence + evidence | High; 2 independent records. Evidence: existing doc + project-completion-report |

### opencode-go/glm-5.2 (paid)
| Dimension | Value |
|---|---|
| Review Style / Lens | DECISIVE OPTION-A ARCHITECT: open-ended architectural verdict with comparison-table format, addresses feasibility head-on (#367) |
| Strengths by task-type | Open-ended architectural review (#367: proposed 'binary embedding' Option A — decisive comparison-table format, addressed feasibility of extending crosslink binary embedding to all tooling) |
| Blind spots | Single session — confidence limited; no security/policy review evidence yet |
| Failure modes | None observed (1/1) |
| Token cost profile | Paid tier (opencode-go) |
| Confidence + evidence | Emerging; single session. Evidence: #367 |

### opencode-go/qwen3.7-plus (paid)
| Dimension | Value |
|---|---|
| Review Style / Lens | DECISIVE VERDICT + STRONG COMPARISON TABLE: 'FUNDAMENTALLY FLAWED' verdict with comparison-to-proposed-fix table (#370) |
| Strengths by task-type | Open-ended architectural review (#370: 'FUNDAMENTALLY FLAWED' verdict on copy-out, binary-embedding Option A, strong comparison-to-proposed-fix table) |
| Blind spots | Single session — confidence limited; no security/policy review evidence yet |
| Failure modes | None observed (1/1) |
| Token cost profile | Paid tier (opencode-go) |
| Confidence + evidence | Emerging; single session. Evidence: #370 |

### opencode/muse-spark-1.2-contributor-free (Zen free) / opencode-go/muse-spark-1.2-contributor (paid)
| Dimension | Value |
|---|---|
| Review Style / Lens | COST-EFFICIENT SYNTHESIS & ADVISORY: concise 5-10m (Zen) / 15-20m (Go) synthesis; structured 8×4 gap-matrix advisory with scoring + hookability mapping (#506); live-replication governance with typed ValidationFailed recovery |
| Strengths by task-type | Large-document synthesis (15-20m Go proven, 5-10m Zen; recommender alternative for 865-line #373 synthesis); advisory matrix construction (8×4 + §14 scoring + hookability, #506 Track C where 3 predecessors froze pp3g-74M3/y5qq/OwID); capability-schema-validation harness + proxy governance (22 tasks ×3 reps ×3 variants, 198 calls +10 retries, C/A 0.267 = 73.3% saving, #498); live replication path ready (--live --model with 3× + 5pp tolerance, #530); Go key stale cheapest-test verification (ses_fbc24c189ffeH3um1r564nlFAW 15:33 UTC streaming, zero Monthly-limit errors) |
| Blind spots | Limited deep adversarial review evidence vs hy3/big-pickle (no head-to-head on same diff with live-system verification #363/#182); single cost-vs-suitability data point (5-10m vs 15-20m) not yet multi-task curve |
| Failure modes | None observed as model failure; DataPolicyError on stale workspace wrk_01KV6… is key-store divergence (env stale, DB fresh wrk_01KZF… sk-yvUg9…), not model fault (Failure-Matrix 2026-08-27 row) |
| Token cost profile | LOW (Go tier 2 cheap, free tier 0) — observed 5-10m synthesis vs hy3 DEAD-UNMARKED silent loss (model-evidence-2026-08-27 lexicon) |
| Confidence + evidence | Emerging-Moderate; 3+ sessions (advisory + harness proxy + live SSE verification). Evidence: #506 (gap-matrix), #498 Tests A-E design/harness (results.md/summary.json), ses_fbc24c189ffeH3um1r564nlFAW (model-discipline.md 15:33 UTC), recommender tier 2, Failure-Matrix 2026-08-27; feedback: model-feedback-muse-spark-1.2-contributor.md (#531) |

---

## ROUTING TABLE — task/review-need -> recommended model + rationale

| Task / Review Need | Recommended Model | Rationale (one line) |
|---|---|---|
| Research / web investigation (cheap) | opencode-go/deepseek-v4-flash (primary) or opencode/muse-spark-1.2-contributor-free / opencode-go/muse-spark-1.2-contributor (cheap tier-0/2 alternative, 5-10m) | Operator rule #147: preferred for research/web; cheap; deep investigation proven (#144); muse-spark 5-10m synthesis proven as cheap alternative (#506) |
| Deep source/mechanism investigation + controlled repro | opencode-go/deepseek-v4-flash | Evidence-first method with verification tables (#144/#145) |
| Fork/plugin implementation with verification | opencode-go/deepseek-v4-flash | Proven Rust + TS implementation with tests (#138/#173) |
| Design review: safety/state-machine/durability | opencode-go/gpt-5.6-luna | Systems/durability lens with named preconditions (#136/#362) |
| Fragile/emergency patch code review | opencode-go/gpt-5.6-luna | MUST-FIX/SHOULD-CONSIDER taxonomy + long-horizon risk (#150/#358) |
| High-value adversarial review / audit | opencode-go/gpt-5.6-luna | Operator reservation for high-value work (#147); plan + remediation rounds (#358/#362); open-ended architecture Option B (#368) |
| Deep adversarial review with live-system verification | opencode/big-pickle | Breadth+adversarial, verified launch.rs live, found #138 bug (#137); source-level catch of init-mechanics bug (#363); recheck APPROVED (#366) |
| Permission/allowlist policy review | opencode/big-pickle (primary) | Exact prefix scoping + two-layer analysis (#130) |
| Design review rounds (r1: edge cases, source verification) | opencode-go/hy3 | Finds what others miss; re-derives from source (#176/#182) |
| Implementation-readiness gate on patch code | opencode-go/hy3 (primary) | Catches compile-level blockers (V1-V5, #182) |
| Fast independent review (minutes) | opencode/ling-3.0-flash-free | 3-min patch review (#151); category-structured (#128) |
| Cheap free-tier triage | opencode/ling-3.0-flash-free | Fast, reliable, free (#128) — nemotron dropped: 2/2 free-tier failures (#360) |
| Backup reviewer when primary hangs | opencode-go/deepseek-v4-flash (paid fallback) or opencode-go/gpt-5.6-luna (high-value) | nemotron free-tier failed 2/2 (#360); use paid fallback (flash cheap, luna high-value) |
| Fast design re-review PASS/CONDITIONAL gate | opencode/mimo-v2.5-free | Structured findings-by-finding verification (#183/#364) — pair with hy3 as primary |
| Final architectural audit / sign-off | google-vertex/gemini-3.1-pro-preview | Comprehensive 6-category audit; 0 findings (existing doc) — budget >=3 min |
| Open-ended architectural review (reject/replace verdict) | opencode-go/glm-5.2 or opencode-go/qwen3.7-plus | Decisive Option-A verdicts with comparison tables (#367/#370); big-pickle for most concrete three-class Option D (#371) |
| Zero-context planning / plan remediation | opencode-go/deepseek-v4-flash | B1-B6 plan (#361) + C1-C4 revision (#365), grounded on disk |
| Large-document synthesis | opencode-go/deepseek-v4-flash (primary) or opencode-go/muse-spark-1.2-contributor (cheap tier-2 alternative, 15-20m) | 865-line synthesis of 7 one-shot reviews (#373); muse-spark proven 15-20m advisory + 5-10m Zen cost-vs-suitability (#506, 2026-08-27 lexicon) |
| CI gate / implementation verification (fast) | cohere/north-mini-code-1-0 | ~30s, zero false positives (existing doc + project-completion-report) |
| Two-tier review pipeline (triage -> deep) | north-mini-code then gemini-3.1-pro | Fast triage then deep audit (existing doc pattern) |
| HIGH-RISK long unattended task (no watchdog) | AVOID free-tier + AVOID flash until #146 watcher lands | Silent-hang class (#129/#138/#142) unrecoverable without external kill |

---

## Cross-model convergence note (session #27, 2026-08-14/15)

Five independent dispatched reviewers (#367-#371: glm-5.2, luna, kimi-k2.7-code, qwen3.7-plus, big-pickle) **all independently rejected copy-out distribution** and converged near 'single source + three-class artifact locus' (Option D) — a strong convergence finding. Synthesis: `docs/research/Tools Distribution Architecture Synthesis.md` (#373).

---

## Routing principles distilled from evidence

> Historical August routing recommendations. Do not apply old catalog entries, paid fallbacks, provider patches, or model-specific authorization as current policy; consult the current launch skills linked above.

0. **FORBIDDEN MODELS (#347): xAI / Grok is strictly and permanently
   forbidden.** xAI models (grok-4.5 and the grok family) must never be
   routed to any task. Violation precedent: #249 ('never use Grok/xAI').
   The models are patched out of the model catalog (user-level plugin
   `~/.config/opencode/plugins/plugin.ts`) — `opencode models` must not list
   them. **Kimi is NOT forbidden** — `opencode-go/kimi-k2.7-code` is usable
   (used on #317/#322; #369: open-ended architecture review — REJECT copy
   model, proposed reference-based symlink/submodule consumption; consistent
   with usable); only `kimi-k3` is extremely expensive (cost-based
   caution, not a ban). See `.crosslink/knowledge/model-discipline.md`.

1. **Match the lens to the review need**: durability-critical designs -> luna; edge-case/implementation-readiness -> hy3; breadth+live-system -> big-pickle; fast triage -> ling/north-mini-code; final audit -> gemini; open-ended architecture -> glm-5.2/qwen3.7-plus.
2. **Cost discipline**: research/web/cheap tasks -> flash (operator rule #147); high-value review/audit -> luna. Do not burn luna on cheap research.
3. **Reliability gates**: free-tier models (laguna esp., nemotron 2/2 on 2026-08-14 #360) and flash have a confirmed silent-hang/failure class — do not use for deadline-critical or unattended tasks until the #146 watcher / #154 durable fix lands. Free-tier Nemotron should NOT be used for deadline-critical reviews.
4. **Backup discipline**: always dispatch a backup reviewer for free-tier primary (#129 -> #132 pattern), but prefer a PAID fallback — nemotron (the original free-tier backup) failed 2/2 on 2026-08-14 (#360).
5. **Scope discipline**: big-pickle needs tight scope + checkpoints (#149 scope-drift lesson); re-scope or kill early on visible drift.
6. **Two-tier pipelines**: fast verifier (north-mini-code/ling) for triage + deep reviewer (gemini/luna/hy3) for audit — the proven adversarial-consensus pattern (project-completion-report §8).

---

## Maintenance — catalog / matrix staleness (#516, epic #255 OPERATIONAL DATA)

> Historical recommender wiring and refresh instructions. No current session-start/end dependency, weekly refresh obligation, recommender deployment, or model dispatch is implied.

The model catalog churns (new model IDs, renames, removals); the live catalog
(`opencode models opencode` + `opencode models opencode-go`) is authoritative
— `models.dev` LAGS the Zen API. The Routing Matrix is evidence-derived and
therefore stale the moment the catalog changes.

**Refresh cadence:** weekly, or immediately when `scripts/session-model-recommend`
emits a staleness warning (matrix lists a model not in catalog, or catalog lists
a model not in matrix).

**Recommender (advisory, #516):** `scripts/session-model-recommend` joins the
live catalog with this matrix and prints per-task cheapest-suitable +
runner-up + cost tier (delta). Output is advisory only — it never overrides an
operator-named model (model-discipline rule #5). The cheapest-test dry-run
`scripts/session-model-recommend --issue <num> --actual-model <id>` compares
recommendation vs the model actually chosen. Staleness warnings fire in both
directions (matrix→catalog missing, catalog→matrix new) and for forbidden
models (grok/xAI). See `SESSION-START.md` wiring.

**On staleness:** add the new model to the appropriate per-model profile (or
create one) with cost/lens/evidence, add routing rows if the task type is new,
and remove/annotate models that disappeared from the catalog (e.g.
`opencode/ling-3.0-flash-free` and `opencode/laguna-s-2.1-free` were in the
matrix on 2026-08-15 but absent from the live catalog on 2026-08-28 — see
recommender staleness output). File updates against epic #255 item (6)
OPERATIONAL DATA and link to this section.

**Evidence toi — FED 2026-08-31 (#531):** `model-evidence-2026-08-27-lexicon.md` + `model-evidence-brief-note.md`
demonstrated cost-vs-suitability as a live decision axis (muse-spark Zen
5-10 m synthesis vs hy3 DEAD-UNMARKED silent loss) — **fed into per-model row** `opencode/muse-spark-1.2-contributor-free / opencode-go/muse-spark-1.2-contributor` and routing table (Large-document synthesis alternative, Research cheap alternative) and dedicated feedback record `model-feedback-muse-spark-1.2-contributor.md` (live-replication note for #498/#530: proxy 198 calls + 10 retries, C/A 0.267 within 5pp, live --live --model path with 3× + tiktoken cl100k_base 0.14.0) rather than hard-coding it in the recommender. Next: #530 live run at temperature >0 to promote Q2/Q3/Q5 from evidence-based to proven.



## 2026-11-28 — ChatGPT GPT-6.2 premature completion during tool-assisted research

- **Observation:** In regular ChatGPT Chat (Plus, Windows desktop browser), a fresh continuation of an archival research task repeatedly returned final responses after successful GitHub, Work Notes and archive retrieval calls, despite explicit instructions to continue through successive batches for approximately 20 minutes. One successful archive materialization was immediately followed by an empty final response. No additional verified semantic batch was completed in the affected attempts; R52 remained the last verified checkpoint.
- **Comparator:** The preceding conversation reportedly completed R47–R52 in approximately 19 minutes under substantially similar instructions. This is a historical project comparison, not a controlled matched trial. Subsequent unrelated web research and GitHub comment submission succeeded in the affected conversation.
- **Failure boundary:** User-visible task completion/control-flow failure after successful tool returns. No visible timeout, permission denial, rate-limit notice or failed retrieval explains the observed stops. Model versus serving/orchestration attribution remains unknown. Earlier assistant assertions of completed source inspection or an external termination were not supported by the visible execution record.
- **Impact:** Repeated operator intervention, wasted interaction time and interrupted research continuity. Exact internal model build, reasoning configuration per attempt, token consumption and backend telemetry unavailable. Changes in reasoning effort were reported not to resolve the behavior; no controlled mitigation test was conducted.
- **Evidence:** Repeated observations within one project session; [public incident report](https://github.com/openai/codex/issues/63723#issuecomment-7241887853). Private source conversation remains restricted. Confidence high in the observed premature completion, undetermined in root cause and generalization across sessions or routes. This does not negate prior demonstrated research capability or establish a universal GPT-6.2 defect.


## 2026-11-30 — OpenCode free reviewer panel (bounded historical-recovery challenge)

**Preliminary task-specific observation; not a benchmark or routing authorization.** Operator-selected `opencode/seaglass-alpha-free#max`, `opencode/beam-free#max`, and `opencode/flint-40b-free#max` via OpenCode 2.4.2 on an isolated private execution host. Controller reported free-route smoke tests and separate reviewer contexts; exact underlying model-family provenance and actual provider billing were not independently established. All three delivered substantive reports (36,236 / 16,011 / 15,679 UTF-8 bytes); coordinator independently verified report hashes. Beam isolated the strongest subsequently source-confirmed missing research intention; Seaglass produced detailed lineage and register critique but overclassified an already-superseded design; Flint corroborated a missing historical trace but misidentified a key and one message locator, missed the early-source/sample-size target and had inconsistent turn counts. Some apparent register defects were packet-extraction artifacts. These observations concern this bounded retrieval-and-reconciliation workload, not comparative quality across models or general recall. Sample selection and tool access differ; no blind ground-truth recall metric, measured usage, cost, or controlled effort comparison. Preserve positive findings and errors; independent adjudication remains essential. Restricted reports and receipts are retained in the authorized operational evidence record; no private source content or locator is published here.


### 2026-12-17 — Independent static review: GPT-OSS 120B and MiniMax M3.1 Flash

Evidence: one matched, frozen source-only review question (68,502 UTF-8 bytes), distinct model families; no reviewer saw peers' reports. Detailed source and adjudication remain in the private project record. These observations are not general benchmark scores or route admission.

- **GPT-OSS 120B** (`openai/gpt-oss-120b`, Vercel AI Gateway, Baseten restricted route, medium reasoning): complete report in 15 s, gateway debit USD 0.0041348 from monthly promotional credits. Two asserted material defects were disproved by targeted execution of the described cases: a claimed/unknown dispatch cannot replay through supported transitions, and a modified request is rejected against its original digest. Missed the real pre-effect local artifact collision. Useful inexpensive fast independent challenge, but poor precision on this state-machine review; require coordinator reproduction and diverse peers, not sole verification. Separate Cerebras upstream 429 and Baseten implicit 4,096-output-token length stop (15 s, USD 0.0035068, no visible report) were transport/configuration failures, not scored reasoning outcomes. Explicit context-derived output limit recovered the slot.
- **MiniMax M3.1 Flash** (`minimax/minimax-m3.1-flash`, Vercel AI Gateway, Fireworks restricted route, medium reasoning): complete report in 232 s, USD 0.02386812 promotional debit. Identified one real material pre-effect failure that the two other reviewers missed: existing local evidence artifacts stranded a new assignment in unknown before network invocation. Red-to-green regression confirmed the correction. Conditional interpreter compatibility concern does not apply to observed Python 3.13.5; older versions not qualified. Careful scope-aware static review and discriminating checks, but long reasoning/output; reserve for nontrivial audit or delta where unique findings justify time. Other observations nonblocking or unverified. No universal superiority claim.
- **HY4 Flash** (`hy4-flash`, Phoenix Grove included allowance): 32 s, changes-required verdict; purported replay requires unsupported direct database reset, disproved with fresh evidence directory, zero provider calls. Registry change judged sound. Cost in currency unknown. MiMo and Kilo Nemotron transport timeouts yielded no substantive review. Kilo route was not admitted for private input; exclude it from policy-conforming assurance and retain incident privately. No model-quality conclusion from these timeouts.

Vercel replacement attempts total USD 0.03150972, exactly reconciled to promotional balance decrease (USD 4.7912838864 → 4.7597741664). Request-level no-training restriction and single upstream restriction were applied; upstream zero-retention not independently established. These findings support differentiated task routing, not unconditional free-route use. Pending mechanical capability registry integration; this is verified qualitative intake.

### 2026-12-17 — Focused corrected-candidate review follow-up

Same project as the preceding observation, new identical focused source-only packet (27,096 bytes). Three independent fresh reviews; all accept the narrow correction, all reports terminal and remotely verified, developer 70/70 regression tests passed. Static-only reviewers did not run tests.

- **GPT-OSS 120B**, Baseten via Vercel, medium: 10 s, $0.0019702 promotional debit; correctly accepts the pre-effect refusal and no-replay guard. Slightly imprecise phrasing about collection after unknown recovery: only already observed evidence is imported, not automatic reconciliation of unknown effects. The earlier low precision on broader review is not erased.
- **MiniMax M3.1 Flash**, Fireworks via Vercel, low: 38 s, $0.00431712 promotional debit; correctly checks its earlier material finding is fixed, notes scope and residual evidence limitations. Loose phrasing about observed-row session block (message-level replay guard versus session-level claimed/unknown block). Compared with 232 s at medium on the broader review, low-effort focused delta was useful; both task size and effort changed, so this is not a controlled reasoning-effort comparison.
- **Inkling 2 Mini**, Fireworks via Vercel, low: 7 s, $0.00255445 promotional debit; short, appropriately scoped correct static acceptance, explicit developer-only test evidence. Suitable provisional fast delta-review candidate; one narrow sample does not establish broad audit competence or superiority.

Exact promotional debit $0.00884177 (balance $4.7506441314 → $4.7418023614), no purchases. DeepSeek V4.1 Flash attempt on this account rejected by gateway free-tier eligibility before any upstream invocation (HTTP403); an entitlement event, not model quality. Replaced with explicitly free-credit-eligible Inkling. Initial Inkling local preparation path error stopped before dispatch; no model failure. Request-level no-training and single-upstream restrictions applied; upstream retention not independently attested. This is qualitative capability evidence, not a launch permission or generalized ranking.


### 2026-12-17 — Synthetic review identity and targeted correction cycle

Two identical-input three-family panels, a deliberately flawed four-row synthetic plan, one model correction and scoped confirmation. Eleven terminal calls on Vercel monthly promotional credits, six structurally valid reviews, one valid correction and four structurally refused reports. Total debit $0.004600006, exact account reconciliation. Independent human/coordinator semantic adjudication separated from structural validation; no private source disclosed in these calls. This small fixture is not a comparative benchmark.

- **GPT-OSS 120B**, Baseten, medium: initial review 5s correctly identified both material errors and copied exact binding identifiers. Confirmation 7s and fresh retry 4s both substantively correct but contradicted accept by representing resolved findings as current material findings. Both refused; no claim of transport failure. Useful challenge, unreliable on this particular confirmation schema.
- **MiniMax M3.1 Flash**, Fireworks, low: two 4s initial reviews both identified both errors, but reproduced the wrong exact digest and in the second attempt also altered the commission identifier. Both refused. Separate 3s correction changed exactly the two defective rows while preserving both unaffected rows verbatim. Strong narrow correction performance here does not erase identity transcription failures.
- **Inkling 2 Mini**, Fireworks, low: 2s initial review and 2s confirmation, both substantively and structurally correct. **Qwen 4 35B A3B**, Alibaba, low: 5s initial and 5s confirmation, both valid, precise. **HY4 Flash**, Fireworks, high: 10s targeted confirmation, valid. Prior successful slots not repeated after replacement. No general ranking or effort comparison.

Design feedback: machine-bound request/result identity should not depend on model transcription of long cryptographic values; distinguish open material findings from confirmed resolutions. Keep mismatched or contradictory historical reports intact; do not silently normalize them into accepted evidence. Results retained in restricted operational evidence; no private repository locators published here. No route authorization or retention attestation implied.


### 2026-12-17 — Scoped agent lifecycle static review and corrected delta

Two three-family identical-input static panels (86,955 and 91,048 UTF-8 bytes), Phoenix Grove included subscription, default provider reasoning configuration, no tool use or external reviewer test execution. All six exact-model streams finished successfully. Coordinator independently adjudicated findings against source and 93 local passing regression tests, plus actual historic-state readback and a targeted cross-lineage test. These are restricted engineering observations, not benchmark rankings, blanket route admission or independent retention attestation.

- **DeepSeek V4.1 Flash 1017**: 42s initial, changes required, several allegations relied on misinterpreting intended global-instruction and coordinator-commission boundaries; nevertheless useful lineage and test-gap suggestions. 42s corrected delta, accept; no material counterexample; differentiated coverage from actual defects. Do not interpret verdict changes as controlled improvement in model capability.
- **HY4 Flash**: 28s initial, changes required, useful explicit projection/authority labels and restart-test gap. 36s delta, changes required; alleged wrong-predecessor path refuted by supported-API execution, remaining malformed-record concern outside single trusted-writer scope. Useful adversarial reviewer; reproduce claims, avoid equating a hypothetical gap with an executable violation.
- **GLM 5.3 Flash**: 106s initial, accept with relevant follow-ups; accurately distinguished declared boundaries from unsupported claims and surfaced historical-review projection gap. 50s corrected delta, accept, concrete function-level analysis and sensible test suggestions. One matched pair, no general latency/quality ranking.

Observed shared plan usage 61.0% → 63.4% → 65.5%; not attributable currency cost or isolated consumption. No paid fallback. Detailed artifacts retained privately. Separate actual synthetic model-cycle evidence remains in the preceding entry.

### 2026-12-19 — Recovered Gemma 4 26B A4B quality observations

See [Gemma 4 26B A4B December feedback](model-feedback-gemma-4-26b-a4b-2026-12.md). December 6 and 9 Cloudflare image-review/artwork trials support promising visual identification and image-to-prompt quality, with a failed museum-review verdict and a reasoning-enabled 1,024-token no-final-output case. December 13 OVHcloud bounded technical review was reportedly mostly correct (~10.42 s). December 19 Vaaya free-model HTTP 200 is an inference-access check, **not** a quality score. These observations are reconstructed from prior session reports, not freshly audited raw receipts. Do not extrapolate to autonomous coding or acceptance authority; keep provider-specific behavior and model identity distinct.
