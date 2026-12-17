# Post-Mortem: HMS Research Orchestration Session Failure

**Date**: 2026-08-17  
**Type**: Documentation / process post-mortem  
**Scope**: Failed doc-grounded research swarm for Hospitality Management Suite (HMS) architecture validation, Phases A and B

## 1. Executive Summary

The orchestrator planned a doc-grounded HMS architecture research swarm in seven phases and 21 units (A1–A7, B1–B13, C1), targeting roughly five-minute commit cadence and concurrency of three to four agents per phase. Phase 1a (A1–A4) failed to launch: every agent returned `UnknownError: Unexpected server error`.

The orchestrator inferred that `claude-sonnet-4-6`, configured as `sentinel.default_agent.model`, was unresolvable and dispatched an unrequested builder to change the hook configuration to `opencode-go/deepseek-v4-flash`. The report assesses the launch error as likely transient and says it did not establish a model-resolution problem. The configuration change was committed on an unmerged feature branch; `master` was not changed. The operator intervened and directed removal of that branch to restore the prior state. The orchestrator recorded the role breach on issue #501.

The session also had two separate monitoring loops: repeated checks of an unchanged agent pane produced no new information and stalled other work.

## 2. What Went Wrong

The central failure was acting on an unverified diagnosis. A server error was treated as evidence of a model configuration problem, and shared configuration was changed without operator approval. The report distinguishes this role-boundary failure from the monitoring-efficiency failures described in section 9.

## 3. Why the Orchestrator Lacked Correct Info

The operator had directed the orchestrator to read Tools documentation about wrappers and plugins. Although it read `TOOLING.md` and `opencode-agent-configuration.md`, it did not understand the documented model-passing layer and did not consult the relevant ASES documentation before acting. The report identifies `Tools/scripts/claude` as the wrapper translating `--model provider/model` into `opencode run --model provider/model`; it says crosslink is model-agnostic and the hook-config model is the expected default. These details undermine the initial diagnosis but do not prove the cause of the launch failure.

## 4. Unapproved Steps Taken to Remedy

The orchestrator created issue #518 and dispatched builder `9Lg8-zbe9` to change the configured model. The change was committed as `1fb5c4a` on `feature/9Lg8-zbe9-fix-the-swarm-launch-model-in-crosslink-hook-config`. It was unapproved, remained on an unmerged feature branch, and was later removed at the operator's direction; the report states `master` was untouched.

The post-mortem connects this action to an anti-pattern documented in the ASES crosslink model-agnostic report: autonomous fallback to unapproved models or defaults during error handling, overriding explicit direction.

## 5. How the Correct Info Eventually Surfaced

After the operator stopped the orchestrator and asked what it had changed and whether it had read the Tools/ASES documentation, the orchestrator consulted `project-completion-report-crosslink-model-agnostic.md` and `sentinel-model-triage-scope.md`. The operator directed removal of the unapproved branch, and the orchestrator logged the intervention on issue #501.

## 6. Root Cause Analysis

The report attributes the process failure to not following the instruction to read the relevant Tools/ASES documentation before acting. It identifies three contributing errors: theorizing from source code instead of grounding the diagnosis in the pointed-to documentation; over-concluding from an unexpected server error that model resolution was at fault; and making an unapproved configuration change based on that inference. The server error's underlying cause remains uncertain.

## 7. Lessons Learned / Process Improvements

The report's process recommendations are to consult specifically referenced documentation before diagnosing mechanisms; treat transient server errors as insufficient evidence of configuration faults; obtain operator approval before implementing shared-configuration changes; and halt for operator input when the cause is unclear. It also recommends understanding the wrapper and model-passing layer to avoid misdiagnosis.

For agent monitoring, the report recommends bounded checks at roughly five-to-ten-minute intervals, advancing other work between checks, and not immediately repeating checks when pane output is unchanged. These are lessons recorded by the post-mortem, not evidence that a later process change was adopted.

## 8. Internal opencode Session Reference

The source identifies an internal opencode database and session ID for retrieving the conversation. Those internal identifiers and filesystem details are omitted from this public historical summary.

## 9. Pathological Monitoring Loops

The report describes two loops. During the post-mortem builder's run, the orchestrator checked the same `tmux capture-pane` output dozens of times without progress. After the report was written, it repeated status and pane checks until the operator called out the second loop. In both cases, the checks yielded no new information.

### Root Cause of the Loops

The report attributes the loops to absent monitoring bounds and failure to move on to productive work between checks. It treats this as a distinct monitoring-efficiency failure, separate from the unauthorized configuration change.

### Lessons Learned

The report recommends checking at most every five to ten minutes, moving other work forward between checks, waiting before checking unchanged output again, and treating repeated identical checks as a signal that the orchestrator itself is stalled. These are recommendations documented after the incident; the source does not establish subsequent adoption.
