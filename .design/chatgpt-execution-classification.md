---
title: Execution Engine Classification - Mechanical Invariants, Gates Around Judgment, and Model Judgment
program: EDASES
layer: Implementation
document_type: Analysis
status: External-Unverified
authority: External
canonical_repository: edases
parent_epic: "#423"
provenance: "ChatGPT independent review of hookability classifications, 2026-08-24, operator-conducted"
verification_status: "claims citing upstream issues/sources unverified - cross-check against issue #455 fact-check pass and direct source inspection"
---

This external, unverified review of EDASES execution-rule classifications argues that “not hookable” often means “not fully decidable mechanically.” It proposes three categories: mechanical invariants; mechanical gates around model judgments; and genuinely judgmental decisions. The engine can require a rationale, evidence, criteria, or legal transition even when a model must supply the semantic judgment. The review’s architectural principle is that models reason about what should happen while the engine owns execution state and constrains what may happen. This is a proposal, not evidence that these controls were implemented or tested. [Original lines 1–39, 378–483, 586–end]

## 1. The biggest classification change

The proposed reclassification treats danger rationale, tier selection, timeout estimates, proven-pattern claims, decision gates, and failure responses as judgments with mechanical envelopes. Correct-alternative selection and skeleton-versus-fidelity remain primarily judgmental absent explicit metadata. The engine could require rationale schemas and supporting evidence, enforce selected deadlines and permitted tier transitions, require acceptance criteria before launch and evidence before completion, or restrict failure responses to legal state transitions. [Original lines 18–39, 344–377, 378–483]

# 2. I would add a fourth category: mechanically enforceable invariants

The review proposes additional execution invariants: bind work item, execution, session, process incarnation, and worktree; record tool-call provenance; detect repeated or absent progress; identify permission waits and queue/backpressure states; and distinguish provider failures by type. These are candidate controls, not reported EDASES capabilities. The review cites OpenCode API surfaces and issues as support, while recommending independent audit of payloads and behavior. [Original lines 40–194, 195–241, 516–535]

### Highest-value additions

Session and worker identity binding could prevent cross-worktree actions, stale-worker mutations, and telemetry attributed to the wrong execution. Tool provenance could associate a tool call with its session, worker, policy decision, arguments, and result, supporting evidence lineage. The review characterizes these as high-value proposals. [Original lines 44–106]

### B. Tool-call provenance

The proposed liveness family extends beyond identical consecutive calls to observable conditions such as repeated failures, unchanged artifacts or state, repeated external-resource retries, and long periods without transitions. Permission-pending timeouts and explicit queued, waiting, stalled, failed, and completed states could distinguish a live but blocked worker from progress or termination. Example thresholds in the source are illustrative proposals, not adopted policy. [Original lines 107–194]

# 3. Your #1 rate-limit detector should probably become broader

The review proposes a provider-backoff detector that classifies rate limits, transient failures, authentication failures, provider unavailability, permanent errors, and unknown failures, then maps them to parked, blocked, retrying, failed, or escalated states. The rationale is to avoid treating provider delays as worker stalls and to use structured error and retry information. This is proposed behavior, not verified implementation. [Original lines 195–241]

# 4. Your webfetch guard is probably too high-level

Instead of only allowing, escalating, or denying fetches, the review proposes tracking request count, bytes, domains, URLs, response size, repetition, elapsed time, and artifact destination. Hard limits and escalation rules could constrain acquisition while a model judges research legitimacy. The numerical examples, including request and byte limits, are illustrative. [Original lines 242–287]

# 5. The wrapper catalog rule is more important than it looks

The proposed launch-contract check would validate model, provider, agent, configuration, tools, MCPs, worktree, issue claim, budget, timeout, and policy version before starting a worker. [Original lines 288–314]

# 6. Pre-flight should become a formal admission gate

Admission is proposed as a gate for identity, issue and claim validity, worktree and branch state, HEAD state, policy, model, budget, and required evidence before execution begins. [Original lines 315–343]

# 7. `>45m atomization warnings` are only partially mechanical

Elapsed time can be checked mechanically, but whether work should have been atomized requires judgment. The suggested response is to require atomization review after a threshold, not to conclude automatically that task design was wrong. [Original lines 344–377]

# 8. Acceptance criteria are much more hookable than classified

The engine could require nonempty acceptance criteria before admission and structured criterion fields, including verification method, status, and evidence, before completion. Whether the criteria are sound remains a model judgment. [Original lines 378–409]

# 9. "Proven pattern" is another hybrid

A model could claim that a pattern is established, while the engine requires a repository reference and retrieved evidence before accepting that classification. The review connects this proposal to Crosslink Index and semantic repository work. [Original lines 410–439]

# 10. Failure-response behavior should absolutely have mechanical enforcement

The engine could constrain legal transitions for failures, recoverable conditions, external dependencies, human decisions, and escalations, and force transitions for specified conditions such as exhausted budgets or permission timeouts. The model may propose a response, but the engine would own state and authorize transitions. These are design examples, not established behavior. [Original lines 440–483]

# 11. One important new capability: external orchestration is stronger than your list implies

The review identifies OpenCode’s `prompt_async` endpoint as a possible coordinator control channel that could wake a coordinator on worker events and reduce polling. It advises against making this a hard dependency until the target version is tested, citing historical propagation and agent/model-selection issues; it proposes specifying agent and model explicitly. [Original lines 484–515; external references 4–6]

# 12. One caveat I would add to your "verified facts"

The review narrows the claim that plugins receive all internal events: the API exposes an event bus, but required payloads and identifiers need event-specific audit. It also cites a Desktop hook-invocation report and recommends CLI/server as the supported enforcement substrate unless Desktop parity is tested. It flags uncertainty around `permission.ask` and PermissionV2, arguing that hooks should be treated as observation/control interfaces while EDASES maintains its own state. These source claims were not independently verified in this document. [Original lines 516–535; external references 1, 2, 7]

# Revised priority

The proposed backlog puts execution correctness first: identity binding, provider error states, admission, permission waits, liveness, legal transitions, provenance, and launch-contract checks. Work quality and coordination follow, including criteria, commit references, session-end evidence, reviewer isolation, repository synchronization, artifact hygiene, and atomization review. Resource controls include network budgets, webfetch escalation, push approval, and signing-key/environment revalidation. Semantic choices such as danger rationale, alternatives, tiers, timeouts, pattern judgments, decision quality, and failure-response choice remain model judgments with mechanical envelopes where feasible. This is a prioritization proposal, not an adopted plan. [Original lines 536–585]

## The architectural rule emerging from this

The review reframes the design question as: what can the engine observe, which transitions can it constrain, and where must a model judge? Its proposed division assigns semantic judgment to the model and admission, identity, state transitions, budgets, timeouts, permissions, provenance, liveness, and evidence requirements to the execution engine. The source is external and marked unverified; its frontmatter specifically says claims citing upstream issues and sources require cross-checking against issue #455 and direct source inspection. The linked OpenCode documentation and issues are retained as originally supplied. [Original lines 1–end; external references 1–7]

[1]: https://github.com/anomalyco/opencode/blob/dev/packages/core/src/plugin/skill/customize-opencode.md?utm_source=chatgpt.com "OpenCode plugin event hook documentation"
[2]: https://github.com/anomalyco/opencode/blob/dev/packages/plugin/src/index.ts?utm_source=chatgpt.com "OpenCode plugin API"
[3]: https://github.com/anomalyco/opencode/issues/34327?utm_source=chatgpt.com "Permission hook issue"
[4]: https://github.com/anomalyco/opencode/blob/dev/packages/opencode/src/server/routes/instance/httpapi/groups/session.ts?utm_source=chatgpt.com "OpenCode session API"
[5]: https://github.com/anomalyco/opencode/issues/26635?utm_source=chatgpt.com "prompt_async SSE issue"
[6]: https://github.com/anomalyco/opencode/issues/21728?utm_source=chatgpt.com "prompt_async agent and model issue"
[7]: https://github.com/anomalyco/opencode/issues/38604?utm_source=chatgpt.com "Desktop plugin hook issue"
