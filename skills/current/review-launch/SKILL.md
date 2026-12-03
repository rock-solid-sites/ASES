---
name: review-launch
version: 1.1.5
description: Launch independent AI reviews with the smallest verified execution route, fixed source revision, explicit model and durable evidence.
status: current
---

# Independent ASES reviews

**Authoritative operational recipe (read fresh):**
`rock-solid-sites/ases-plugins/docs/INDEPENDENT-REVIEWER-WORKING-RECIPE.md` on `main`.
Separate Phoenix Grove provider configuration (**route evidence, not unlimited spend authorization**): `rock-solid-sites/ases-plugins/.github/reviewers/phoenix-grove.env.example`.
Historical route detail: `rock-solid-sites/ASES/docs/methodology/Agent Model Launch Routes.md` (dated; do not assume the old VPS is available).

## Standard Phoenix Grove panel (operator convention, 2026-12-02)

"Run Phoenix Grove reviewers" means one independent bounded review each by `deepseek-v4.1-flash-1017`, `mimo-v2.6-flash`, and `glm-5.3-flash` on the requested target, under the existing approved included allowance. This is scoped operator authorization, not permission for purchased credits, paid overflow, automatic retries or fallback. Do not ask the operator to repeat the configuration or model list.

For source-only reviews, follow the current recipe's **Standard Phoenix Grove panel** section: direct single-message Phoenix Grove chat-completions requests, preferably on TierHive VPS, via VPS Control from ChatGPT or existing authorized SSH/local execution from Codex/other agents. Verify allowance and exact route once per panel, pin the smallest sufficient packet, dispatch separately acknowledged jobs, reconcile actual inventory before any retry after an ambiguous acknowledgement, and retain validated reports/receipts. This route is demonstrated by all three completed reviews in WNASES-59; it does not require GitHub Actions or Codex as a reviewer harness. For tool-dependent reviews use the appropriate isolated qualified route. Do not bypass a platform rejection. Read the recipe for credential-safe launch details; never send secrets through model context.

Do not impose a reviewer completion-token cap. Omit the parameter where supported; if required, use the provider's verified maximum rather than an arbitrary lower value. Let reviewers finish. Only a specific operator-authorized resource constraint justifies a lower cap. Funding, paid-overflow and execution safety rules remain unchanged.

Report elapsed process time, completion and substantive findings by default; keep provider token counts in machine/accounting evidence rather than routine operator summaries. Compare actual elapsed times with task/route differences in mind. No new inference merely to test launch readiness.

## Mandatory model/billing admission

Before preparing or triggering any independent reviewer workflow, apply the current **ChatGPT coordination launch convention** and its **funding/entitlement types** in `skills/current/agent-launch/SKILL.md`. Declare the exact model/provider/account/funding route. **For OpenCode reviews**, eligible **Go subscription** and verified **zero-price Zen** remain approved; separately operator-approved NVIDIA, OpenRouter, Vercel or other API routes may also be used with an explicit bounded subscription, promotional/free-credit, purchased API-credit or free-tier entitlement. The presence of a key, credits, or a model in the catalog does not itself authorize spend. This OpenCode entitlement rule **does not ban Phoenix Grove**. **For separately authorized Phoenix Grove/Codex reviews**, pin the independent `pgs2` provider, exact PGS model, supported Codex CLI configuration, host, scoped authorization, runtime/allowance and `fallback: none`; verify provider credential presence and retain usage/cost uncertainty. Historical successful runs establish reachability, not unlimited spending permission. If the chosen route is unverified or unauthorized, stop before dispatch; do not silently switch models/providers. No invocation is necessary merely to test these instructions.

**Per-model and per-funding admission:** A mixed provider catalog (including OpenCode Go/Zen, NVIDIA, OpenRouter or Vercel AI Gateway) is never approved wholesale. Track the **selected funding source** separately from the model's price: (1) included subscription allowance, (2) purchased/prepaid API credits, (3) promotional/free credits, (4) genuinely free model/free-tier inference. A provider can offer several at once. Verify current entitlement, actual balance/limits, credit expiration, authorized budget and overflow/fallback behavior for the exact account/model/endpoint. Stop on unknown or automatic paid promotion; an authorized *bounded* prepaid-credit route is not equivalent to unapproved API spending. This does **not** revoke separately authorized Phoenix Grove PGS2 reviews or confer blanket authorization on any provider.

**Necessity/admission reviews:** When reviewing a proposed experiment, apply the [canonical experiment and decision admission procedure](../../../docs/methodology/ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md#experiment-and-decision-admission). Bind the decision-only packet (if used) to the full frozen registration, use the typed verdict/action contract and separately check the actual recommendation's meaning. Preserve failed/conflicting results; do not vote-shop or confuse a recommendation with dispatch authority. Apply the [strategic relevance and continuation policy](../../../docs/methodology/AI%20Orchestration%20Guide.md#strategic-relevance-and-continuation) when necessity or scope is the actual review question. Distinguish an out-of-scope claim limit from a parent blocker; do not require proof below an accepted trust boundary or anchor a clean-room conformance review with irrelevant process history. This is a review lens, not a requirement to review every test.

## Select the review mode and verify independence

Apply [review modes and provenance](../../../docs/methodology/AI%20Orchestration%20Guide.md#review-modes-and-provenance) and, for clean-room tasks, the [Clean Room Execution Guide](../../../docs/methodology/Clean%20Room%20Execution%20Guide.md). Verify the artifact-producing family and approved target reviewer family from trusted dispatch evidence before claiming formal independent review. Same-family checks are operational acceptance, not formal independent evidence; unknown provenance is unverified. Do not ask receivers to identify themselves. Separate exploratory design criticism from frozen-claim falsification; withhold process history and peer verdicts where independence requires it. Select a conceptual/ontology lens only when the claim or design needs it. Reviewer counts and capability rankings remain workload-specific hypotheses, not fixed model mandates.

## Select the execution class

- **Bounded, read-only review:** use the standard Phoenix Grove VPS source-only route above when requested. For other approved reviewers, or separately authorized alternatives, use the verified GitHub Actions route with a pinned source revision, exact model, restrictive effective permissions, bounded execution and validated report. Independent requests/jobs must not receive peer reports; no automatic paid retries or silent model substitution.
- **Deep source/runtime investigation:** GitHub Codespaces, Modal, or another approved disposable environment when the agent needs to inspect a whole codebase, repeatedly run tests or reproduce a site/app bug. Keep source pinned, permissions appropriate to the target and effects bounded. Preserve verified checkpoints/commits and independent verification evidence. This is a placement guideline, **not** a claim that a generic deep-investigation launcher is deployed.

## Review execution

1. Specify the question, source repository, exact commit, relevant tests, desired independence and approved model/provider. Do not provide previous reviewers' verdicts as undisclosed anchors.
2. Before launching, read the current reviewer recipe and verify only the selected route's actual prerequisites (credential binding, host/launcher, capability limits and funding); no unrelated CI or CLI checks for direct source-only requests. Do not claim the three Phoenix Grove models work based solely on the older DeepSeek connectivity probe: the operator separately confirmed all three produced reviews on 2026-11-17; cite actual run evidence when available.
3. Read-only reviews must not run untrusted code or expose secrets to a model by default. Distinguish a prompt saying "do not use tools" from enforced deny-all permissions.
4. Bound runtime; classify zero-byte success, timeout, explicit errors and quota exhaustion as failed review. Keep partial/incomplete output separate from verified findings.
5. Preserve source SHA, model, workflow run, prompt/context hash where available, raw report, findings with falsifying tests, and honest limitations. Cost or provider token accounting is `unknown` unless verified. Apply [model capability evidence intake](../../../docs/methodology/ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md#model-capability-evidence-intake) when review feedback arrives, including failed and inconclusive reviews; preserve the verified registry receipt or pending intake.
6. Re-review changes only when warranted; submit material findings to concrete tests. Stop on failed credentials or depleted provider quota; request approval before fallback.

No GitHub, OpenCode Go or Phoenix Grove credentials should be copied into the skill. Never make an additional paid invocation solely to prove this document was read.
