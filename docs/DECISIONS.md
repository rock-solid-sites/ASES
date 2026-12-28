---
title: ASES project decisions and open questions
version: 1.0.0
program: ASES
layer: Methodology
document_type: Guide
status: Active
authority: Derived
canonical_repository: ases
last_updated: 2026-12-28
---

# What has ASES already decided?

Find the question below. Follow the linked source for the reasoning, exact scope and evidence. **Reuse the decision within its scope.** A new implementation problem may leave the original decision intact.

[Project boundaries](#project-boundaries) · [Computation and authority](#computation-and-authority) · [Engineering and review](#engineering-and-review) · [Models and resources](#models-and-resources) · [Tools and workspaces](#tools-and-workspaces) · [Missing decisions](#missing-decisions)

**How to read this guide.** A requirement states what must hold. A design decision selects a way to proceed. An experimental result covers only the conditions tested. Each row separates the part to reuse from what still needs evidence. The linked owners govern if this summary falls behind.

## Project boundaries

| Question | What to carry forward and why | What still needs evidence |
| --- | --- | --- |
| Are EDASES, ASES and the engine the same thing? | [EDASES investigates, ASES defines a method, the engine implements selected requirements](../ORIENTATION.md). Keeping them separate lets implementation change without silently revising the method. | Whether a particular mechanism meets the [requirements](requirements/Methodology%20to%20Requirements%20Mapping%20Specification.md). |
| Does a new session need to read everything? | [Accepted decision ASES-22](architecture/Task-Scoped%20Information%20Architecture%20Decision%202026-11-21.md) chooses information by task before compression. Fixed startup bundles obscure which sources actually apply. [Comparison and field evidence](../research/agent-information-topology/greenfield-task-context/README.md). | Whether a given task received every governing constraint. A discovery hit cannot establish that. |
| Which record should I resume from? | [Ownership](README.md#ownership-of-decisions-and-state) separates human intent and decisions in Projektor, verified work position in Work Notes, and versioned technical sources and evidence in Git. This avoids competing copies of the same account. | Current position and authorization for the particular task. Use the [handoff method](methodology/ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md) when records disagree. |
| Does an older instruction still apply? | Check [authority and supersession](standards/Documentation%20Standard.md) and the [history of the reasoning](research/syntheses/Research%20Synthesis%20-%20Architectural%20Pivot.md). Preservation lets us inspect rejected alternatives. | Whether the source still governs this question. The [document inventory](README.md#full-document-inventory-and-reconciliation) reports declarations at a particular revision. |

## Computation and authority

| Question | What to carry forward and why | What still needs evidence |
| --- | --- | --- |
| What is Kernel-0 minimizing? | [Design goal](architecture/Execution%20Engine%20Vision.md#established-authority-and-continuity-requirements) — the smallest object that constrains computation while allowing the required work. Rejecting everything would fail this test. | Which distinctions are indispensable under the [specified guarantees](research/kernel-0/Kernel-0-Evidence-Packet.md). |
| Why do Work Units exist? | [Isolation is required](requirements/Methodology%20to%20Requirements%20Mapping%20Specification.md#state-management). Models must be able to work without gaining access to each other's work. An empty unit remains bounded. | Whether each implementation enforces isolation and continuity. The [construction](research/kernel-0/Kernel-Work-Unit-Reconstruction.md) establishes no uniqueness claim. |
| Why ORDER? Was it TICK, RUN or a fourth primitive? | [Two challenges, build review and launch decision](research/kernel-0/ORDER-review.md) established explicit ordering for the three-primitive design. A pending effect can lose permission before commitment. | Whether any particular realization needs extra machinery for stronger guarantees such as elapsed-time limits. |
| Does every unit need an attached executor? | [Component design and its interpretation](architecture/Execution%20Engine%20Vision.md#interpretation-and-evidence) supersede the mandatory three-level hierarchy. Preserve a continuing position where replacement requires it. | Which positions must be independently replaceable in the chosen configuration. |
| Can a late reply prove a revocation failure? | [Decision versus reply order](research/kernel-0/W6-decision-and-reply-order.md) separates an already committed effect from a pending one. An unread success may survive withdrawal. | The actual ordering at the protected effect, including any external service. |
| Is the engine complete? | [Experiment history](historical/Engine%20Architecture%20and%20Experiment%20History.md) and [later verification evidence](research/kernel-0/README.md) qualify results by prototype and failure assumptions. | Integrated behavior, independent acceptance and deployment each require their own evidence. |

## Engineering and review

| Question | What to carry forward and why | What still needs evidence |
| --- | --- | --- |
| Is a promising idea ready for a builder? | [Bounded build method](methodology/ASES%20Bounded%20Project%20Build%20Method.md) separates settled requirements from choices a builder would otherwise invent. | Exact scope, inputs, acceptance and unresolved decisions for this build. |
| Must every problem use a state machine or a particular language? | [Model applicability](methodology/State-Model%20Applicability%20and%20Reuse%20Method.md) and [realization selection](methodology/Implementation%20Realization%20and%20Assurance%20Selection%20Method.md) start from the properties to preserve. | Adequacy of the model and correspondence of the implementation are separate claims. |
| Should we fork or modify an upstream tool? | [Upstream compatibility](methodology/Software%20Customization%20and%20Upstream%20Compatibility%20Method.md) favors the smallest supported difference to retain future upgrade paths. | What upstream already supports and how a local change survives updates. |
| Does agreement among reviewers settle a claim? | [Review methods](methodology/AI%20Orchestration%20Guide.md) and [clean-room procedure](methodology/Clean%20Room%20Execution%20Guide.md) require attention to the question, evidence and independence. Preserve substantive dissent. | Which objections the revision actually resolves. See [assurance evidence by source](research/Testing%20and%20Assurance%20Source%20Map.md). |

## Models and resources

| Question | What to carry forward and why | What still needs evidence |
| --- | --- | --- |
| How should a model result be interpreted? | Separate [outcomes](research/frameworks/Evaluation%20Framework.md), [how they were measured](research/protocols/AI%20Evaluation%20Protocol.md) and [observations about a route](research/registry/AI%20Capability%20Registry%20Specification.md). A harness failure alone cannot establish a model limitation. | Transfer to a different model version, task, harness or environment. |
| Does a listed provider imply usable capacity? | [Account inventories](../research/provider-registry/README.md) capture dated observations. Catalog presence, entitlement and authorization can change independently. | Check the [current launch route](../skills/current/agent-launch/SKILL.md), funding and availability before dispatch. |
| Can a feasible Resource Solver plan launch work? | [Solver evidence and reconciliation](research/Resource%20Solver%20Specification%20Reconciliation%202026-11-02.md) separate planning, admission, reservation, use and settlement. A feasible proposal supplies no authority by itself. | Whether the admitted route still satisfies current constraints and the actual usage was reconciled. |

## Tools and workspaces

| Question | What to carry forward and why | What still needs evidence |
| --- | --- | --- |
| Does a shorter tool identifier preserve intent? | [Identifier-first studies](research/Identifier-First%20Tool%20Calling.md) distinguish identity from understanding what operation to request. Some comparisons retained supplementary descriptions. | Fidelity and cost with the proposed interface and a matched baseline. |
| Does shared tooling belong inside the engine? | [Distribution reviews](research/Tools%20Distribution%20Architecture%20Synthesis.md) treat shared maintenance and drift as cross-project questions. | Which owner controls the change and how downstream copies remain current. |
| Does the Researcher Harness define the whole system? | Its [project charter](../tools/researcher-harness/PROJECT.md) defines scoped research instruments and handoffs. The [experimental baseline](../tools/researcher-harness/README.md) has narrower claims. | Which instruments actually ran and which results survive restart. |
| Is Paseo required for conversation continuity? | [Workspace reconciliation](research/Paseo%20Conversation-First%20Integration%20Roadmap%202026-10-31.md) separates access to original conversations from one proposed supervisor. | Whether the chosen workspace preserves identity, links and continuity. |
| What did the Projektor trial establish? | [Trial record](proposals/2026-11-02-testing-debugging-ontology/projektor-workspace-trial-plan-2026-11-05.md) distinguishes demonstrated use from broader adoption and operational tests. | Check the individual restore, mobile, cost and upgrade findings before relying on them. |
| Where does code research evidence live? | [CodeGraph execution contract](../research/codegraph-ci/README.md) ties findings to source, operation, release and retained evidence. | Whether a [new investigation](../skills/current/codegraph-repository-research/SKILL.md) matches those conditions. |

## Missing decisions

A missing row means this guide has a gap. Search the [source index](README.md), related project records and prior review names before declaring the question open. Look for older terminology and the decision that followed the review.

When recovering a decision, link the governing source and the evidence that changed the outcome. Record the rejected alternative, the reason, and the precise remaining question at the source. Update the matching row here. Keep private material at its authorized home.

If a new observation contradicts the decision, identify the failed assumption or changed requirement and reopen that part. If the evidence is simply hard to find, repair the route to it. [System feedback](../system-feedback/INDEX.md) records recurring usability problems.
