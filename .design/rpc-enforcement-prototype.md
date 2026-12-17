---
title: EDASES Execution Authority - RPC Enforcement Prototype
program: EDASES
layer: Implementation
document_type: Experiment Design
status: Proposed
authority: Derived
canonical_repository: edases
parent_epic: "#441"
classification: v2-integration successor to the ases-tools thin CLI - build order CLI first, RPC core second
related_documents:
  - crosslink-auto-export-plan-v7.md
  - docs/research/deep-research-423-support-systems.md
  - agent-tooling-and-permission-enforcement.md
---

# EDASES Execution Authority — RPC Enforcement Prototype

> Historical candidate experiment design for issue #441. The supplied record reports no experiment outcomes or implementation/acceptance decision. This proposal is not an accepted enforcement architecture. Its ASES-specific requirements are superseded by the current Execution Engine Vision and Kernel/Work Unit research; the identifier-first RPC/authority reconciliation carries forward questions about bypasses, authority, and failure while separating them from this design’s OpenCode/Rust and build-order assumptions.

## Objective

Assess whether a thin OpenCode plugin can send tool requests to a local Rust core and establish a reliable, low-overhead, machine-readable enforcement boundary for ASES.

### Hypothesis

The plugin would intercept agent tool use and delegate decisions to a durable state and policy authority outside model context, enforcing methodology mechanically rather than through prompts. The document explicitly frames this as an experiment, not an architectural commitment.

## Minimal architecture

Proposed flow: OpenCode → EDASES plugin → local RPC → EDASES Rust core, containing state, policy, lifecycle, and admission components → a decision returned to OpenCode. The prototype was scoped to prove the enforcement boundary, not to implement the full state machine, issue tracker, Crosslink replacement, semantic liveness system, or Orchestrator.

## Experiment 1 — Basic interception

Propose testing interception across ordinary tools, shell, subagents/tasks, background execution, MCP, and other harness execution paths. Requests should identify session, agent, tool, invocation, arguments, and relevant context. The proposed pass condition is that every tested path reaches authority before execution; any unaccounted path is a failure unless explicitly excepted.

## Experiment 2 — Hard policy enforcement

Propose implementing ALLOW, DENY, and REDIRECT, with compact machine-readable rejection details that let an agent recover. Test evasion by changing arguments or tool names, using shell wrappers, delegating, or switching execution mechanisms. The design distinguishes prompt-level instruction from an operation that cannot execute in the current state.

## Experiment 3 — Stateful policy

Propose a simple cross-call rule: permit the first three task invocations, then redirect the fourth to Swarm. The core would need to retain state across calls, demonstrating stateful authority rather than a stateless permission check.

## Experiment 4 — Lifecycle gate

Propose testing a MODEL_SELECTION_PENDING state. A tool request would wait or be denied until an operator or Orchestrator resolves model choice and the state transitions. The experiment asks whether the harness can suspend and resume the same operation; if not, the limitation should be recorded.

## Experiment 5 — Failure semantics

Propose terminating the Rust core while an agent is active and examining normal, read-only, recovery, and already-running operations. Compare fail-closed, fail-open, and restricted safe-mode behavior. The stated constraint is that the support system must not create a worse failure mode than the failures it is intended to prevent.

## Experiment 6 — Performance

Propose measuring RPC latency, throughput, concurrent-agent behavior, CPU and memory use, startup/restart time, additional model tokens, and recovery time after denial or redirection. The design treats total token consumption—not RPC latency alone—as a key question, asking whether moving policy out of model context measurably reduces it.

## Experiment 7 — Structured protocol recovery

Propose comparing compact structured decisions with natural-language policy instructions. Measures would include recovery success, token use, turns, and incorrect retries. The example redirect carries a required operation, reason, requested parallelism, and maximum; it is illustrative, not a reported result.

## Experiment 8 — Adversarial bypass

Propose testing bypasses through subagents, background agents, MCP, shell wrappers, nested launches, direct Crosslink or OpenCode invocation, alternate tool names, concurrent calls, malformed requests, and process restarts. Each discovery would be classified for elimination, explicit permission, moving the enforcement boundary, or as a harness limitation. The design warns against assuming an interception hook covers every path.

## Experiment 9 — Crash and recovery

Propose killing and restarting the core to determine whether authoritative state can be reconstructed from durable storage. Tests would cover active sessions, pending gates, outstanding decisions, agent identity, work-item state, and resource state. The proposed constraint is that enforcement-critical information cannot depend on volatile process memory.

## Experiment 10 — Protocol as agent execution language

Propose exploring structured EDASES operations—dispatch, kickoff, swarm, inspect, request approval, report, complete, merge, and retry—in place of exposing raw execution primitives alone. The hypothesis is that RPC might serve as the agent’s machine-readable methodology protocol as well as an authorization API; this is exploratory, not an adopted design.

## Success criterion

The proposed success criteria are reliable interception, mechanical blocking, stateful policy, structured recovery, acceptable latency, safe core failure, no unacceptable token overhead, and no unaccounted execution bypasses. Even a successful experiment would establish only a viable execution-authority substrate, not the final EDASES architecture; further research would still need to determine state, policy, coordination, and harness adapters.
