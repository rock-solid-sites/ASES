---
title: IF-001 — Console and launcher model-facing usability
version: 2026-12-17.1
program: ASES
layer: Research
document_type: Research Finding
status: Draft
authority: Derived
canonical_repository: ases
last_updated: 2026-12-17
---

# IF-001 — Console and launcher model-facing usability

Date: 2026-12-17. Perspective: GPT-6.2 ChatGPT, coordinating development and independent review; exact serving configuration not independently established. Systems: general Console, unified launcher, Resource Solver, Observer, persistent Agent. Tags: cognitive, discovery, interaction, recovery, epistemic. Status: design feedback, unimplemented/untested as a composed interface. Source: operator-requested model feedback following the review incident; [sanitized failure evidence](../../docs/research/registry/Failure-Matrix.md#review-execution-and-reflectionaction-disconnect--2026-12-17). Original private conversational context remains with its owner.

## Original feedback (model's own wording, excerpts)

> Yes. I would strongly prefer to use it. I would retain the underlying architecture but change how much of it the model needs to interact with directly.
>
> The five operations — discover, launch, inspect, continue and stop — are good primitives. However, I would not want to be responsible for composing them manually for every ordinary assignment.

> I would still want to select particular models or environments when there is an intellectual or experimental reason to do so. But explicit selection should be an option, not a routine obligation.

> A response that says a launch failed leaves me with another reasoning problem. A response that identifies the failure boundary, remaining eligible alternatives and available recovery operations is substantially more useful.
>
> Where recovery is deterministic and already authorized, I would prefer the system to perform it without involving me at all.

> I would prefer to inspect the review panel as a whole rather than track three unrelated execution sessions.

> I want access to detailed diagnostics, model capabilities, actual usage, receipts and provider-specific controls. I do not want all that information injected into my reasoning context every time I launch something.

> Minimize the reasoning required to perform work that is not itself a reasoning task.

> There is an important distinction between making a capability accessible to a model and making it cognitively inexpensive for a model to use.

These are stated preferences and reasoned expectations from the model that performed the work, not evidence of human-like experience, measured token savings, or proof that a proposed interface prevents failure.

## Context and rationale

The actual assignment was a three-family independent source review. Substantive judgment, not infrastructure preparation, was the goal. Preparation succeeded; a local dispatch rejection and subsequent action-selection failures left zero reports. The coordinator had to reason about provider eligibility, funding, model IDs, privacy, launch mechanics, task and result custody simultaneously. Other work established that some routes were operating, but this did not establish their eligibility for this exact private task. The failure's internal cause is unknown. This is a plausible motivation for removing incidental coordination work, not a controlled comparison.

## Preferred interaction (illustrative, not schema)

A normal request could declare task type independent_review, immutable input reference, 3 reviewers, distinct families and free-or-included funding. The system resolves exact eligible routes under existing grants, launches independent fresh contexts with identical inputs, and returns a stable objective-level handle. When appropriate the caller explicitly pins provider/model/effort/environment. The five existing operations remain useful primitives; a higher-level recipe/composition may expose the common intent without forcing repeated inference about the plumbing. No mandatory new service, global controller, or automatic authority expansion.

Default response: objective, admitted/running/terminal/unresolved counts, next useful action (if any), compact actual result references and reasoned exception classification. On-demand inspection reveals exact identities, allowance observations, receipts, diagnostics and provider-specific options. Do not flatten unknown admission into failure, or accepted transport into result completion. Preserve native execution identity and partial work when a session changes.

## Candidate requirements and discriminating checks

| Candidate | Ordinary-use check | Guard / counterexample |
| --- | --- | --- |
| Intent-level invocation | From a pinned packet and declared constraints, obtain three substantive eligible independent reports without manually constructing provider requests. | Wrong/missing source, unauthorized input, unsupported role or no eligible family: visible precise block; no model/authority invention. |
| Authorized recovery | Known route unavailability; preserve completed reports, resolve remaining slot through separately eligible alternative if authorized. | Unknown admission reconciled first; denied action not bypassed; no paid or unapproved private-data fallback. |
| Objective-level handle | Inspect panel across interruption/restart and a permitted route replacement; same objective, exact per-attempt identity and report provenance. | No duplicate result/dispatch or family-count inflation; independent reports remain independent. |
| Progressive disclosure | Default compact status tells caller what to do; underlying diagnostic/receipt data available on demand with correct scope. | Relevant constraints, unknowns and decisive errors never hidden or silently clipped. |
| Explicit control | Caller can intentionally pin a specific model/effort/environment; exact selected identity recorded. | No silent substitution or unapproved effort/limits. |
| Cognitive economy | Comparable workflow, less unnecessary inference and interaction without loss of outcome, evidence, authority or recoverability. | Count actual task completion first; fewer calls or shorter context alone is not a success. |

## Evaluation plan (candidate, not launched)

Use equivalent scoped independent-review workloads with frozen source/question, family constraints and funding/privacy policy; compare existing manual orchestration with the composed interface. Historical incident is an incomplete baseline, not a matched control or a measured performance rate. Test deterministic fixtures for negative admission, unknown outcome and duplicate prevention; use authorized ordinary live work for real reports. Record exact model/harness configuration, token usage (only actual attributable figures), calls, elapsed time, operator interventions (distinguish consent from routine correction), operational choices needed, report count/quality, provenance, failures and recovery. Repeat with different eligible model families when useful; preserve disagreement, missing metrics and costs shifted to other systems. Avoid inventing an aggregate usability score or requiring universal thresholds. Compare successful workflows too.

## Ownership and follow-through

Console: model-facing input and concise outputs, discovery, on-demand inspection. Solver: eligibility, family/role suitability, funding and authorized alternatives. Launcher: admission, actual execution and reconciliation. Observer: factual progress/exception evidence. Agent System: objective/assignment identity and continuity. These are responsibility boundaries, not mandated network dependencies. Owner decisions and scoped implementation/evaluation belong in existing projects; not a competing orchestration subsystem. Related feedback: [IF-002](../operational-issues/persistent-execution-degradation-2026-12-17.md).

Disposition: owner agreed feedback is worth integrating and authorized collection and design/build intake. Specific interface, recovery policies and evaluation thresholds remain design decisions; no implementation or test result claimed. Add independent model perspectives as separate attributed entries; update the disposition when a scoped change is adopted and actually evaluated.
