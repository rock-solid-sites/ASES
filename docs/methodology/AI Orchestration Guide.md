---
title: AI Orchestration Guide
version: 2026-12-04.1
program: ASES
layer: Methodology
document_type: Methodology Specification
status: Active
authority: Canonical
canonical_repository: ases

depends_on:
  - Concept: Levels of Abstraction
  - AI Capability Registry

consumed_by:
  - Methodology to Requirements Mapping Specification
  - Execution Engine Vision
  - docs/methodology/ASES Task-Scoped Information and Handoff Method.md
  - docs/methodology/Implementation Realization and Assurance Selection Method.md
  - docs/methodology/State-Model Applicability and Reuse Method.md
  - skills/current/compact-prompt/SKILL.md
  - skills/current/review-launch/SKILL.md
  - skills/current/workflow-orchestration/SKILL.md
  - tools/researcher-harness/PROJECT.md
  - tools/researcher-harness/CONSOLE.md
  - tools/researcher-harness/OPERATIONS.md
  - tools/researcher-harness/README.md

related_documents:
  - Evaluation Framework
  - docs/methodology/ASES Task-Scoped Information and Handoff Method.md
  - docs/historical/Harness Setup and Permission Design History.md

supersedes: []
last_updated: 2026-12-04
---

# AI Orchestration Guide

## Status

**Methodology Specification**

This document defines the principles by which ASES coordinates AI systems, supporting tools and human participants during software engineering.

Unlike the AI Capability Registry, this document is normative rather than descriptive. It defines recommended orchestration practices based upon the current body of evidence produced by EDASES.

---

# Purpose

No individual AI system is expected to excel at every software engineering task.

ASES therefore treats software engineering as a process of orchestrating specialised capabilities rather than relying upon a single general-purpose system.

The purpose of orchestration is to maximise software quality while minimising cost, time and opportunities for human or AI error.

---

# Scope

This document defines:

- orchestration principles and general procedural policy
- role assignment
- collaboration patterns
- review structures
- escalation strategies
- validation responsibilities

Specific implementation mechanisms are outside the scope of this document. This is the current general orchestration methodology, not a harness configuration or universal startup prompt. For task preparation and operational routing, use the [task-scoped handoff method](ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md) and select only applicable [current skills](../../skills/current/README.md).

## Current reasoning principles

The earlier EDASES core prompt iterations are consolidated here as methodological principles, not instructions that must be injected into every session. Distinguish observation, inference, hypothesis and unknown. Prefer measured, verified outcomes to plausible explanations; state confidence limits, missing evidence and plausible alternative explanations. Test important assumptions with the cheapest meaningful falsifier. Evaluate proposals against risks, dependencies, trade-offs and operational implications; do not defend a particular tool, technology, model or method by default. Explain material reasoning clearly to technical and nontechnical participants. Learn from successful and failed work, including recurring operator corrections; retain the evidence and rationale for later reuse.

---

## Strategic relevance and continuation

Apply governing constraints to the **selection of questions**, not only execution permissions and qualification of claims. Resolve questions at the highest abstraction level sufficient for the parent objective. Before materially descending another layer, attempting to discharge a trusted assumption, or making a locally unresolved detail the next obligation, identify the open parent decision or legitimate learning objective that work could change. If none exists, record the assumption or claim limit and close that branch. Novel questions remain welcome where they could materially alter the objective, required contract, assumptions or alternatives; no predetermined outcome, per-deduction justification, new register or ritual is required. If credible evidence challenges a settled premise, surface the challenge to Strategy rather than silently broadening scope.

Distinguish (1) an out-of-scope detail or limit on a particular claim, (2) a practical obstacle to one branch, (3) a conceptual conflict requiring Strategy disposition, and (4) a genuine blocker to the parent objective. A trusted boundary does not make the internal realization of every premise an engineering deliverable. Preserve the composition and conformance obligations that actually belong to the objective. A blocked or completed branch is not a reason to terminate an ongoing assignment when other useful authorized work remains.

At branch completion, material blockage or resume, reassess the parent objective, existing evidence and next relevant question. Pursue independent successor work within authority rather than repeat settled work or wait for an operator to choose each deduction. Stop or transfer when the assigned objective is genuinely resolved, no useful authorized path remains, or Strategy disposition or new authority is necessary for further progress. A checkpoint preserves position, not new scope or execution authority. For sustained research the coordinator observes available outputs and assesses progress, and the controller owns passive evidence custody and verified publication by default. Do not require periodic researcher-authored checkpoints or inject operational summaries; an intermediate result or completed turn is not necessarily the end of the authorized research campaign. Request researcher-authored preservation only for material otherwise-unmitigated loss risk at a natural scientific boundary. Substantive evidence, experiment and Strategy requests and genuine completion remain researcher responsibilities. Unemitted reasoning is not an observable checkpoint, and publication is not scientific acceptance. Strategy assesses conceptual relevance and dispositions; Orchestration checks scope and actual authority before routing evidence requests, admitting execution or acting on blocker dispositions, without acquiring scientific decision authority. Use the existing experiment admission procedure for actual new investigations that require admission.

The caller selects allowance-driven, duration-driven or bounded-work execution as appropriate, preserving external monitoring, authorized limits and recovery. The Agent should not receive model identity, entitlement, credit/reset, external allowance or unrelated resource information merely to manage the caller's resources. Include resource or duration constraints only when intrinsic to the work or necessary to the assigned responsibility. External termination or interruption is not scientific completion; retain the last verified position. Do not manufacture work just to fill an allowance.

**Evidence basis and limits:** the [substrate-reduction continuation retrospective](../research/registry/model-feedback-codex-substrate-continuation-2026-11-30.md#research-scope-application-and-checkpoint-drift--2026-11-30) supplies the observed scope and stopping failure modes. This policy states the operator's required workflow, not an empirical guarantee of its effectiveness. Reassess it under Workflow Evolution if observed premature returns, scope drift, loss of research position or manufactured work persist. The subsequent [sustained inquiry record](../research/registry/model-feedback-codex-substrate-continuation-2026-11-30.md#sustained-inquiry-with-premature-return--2026-12-01) distinguishes continued scientific work from execution continuation. Neither that record nor this policy establishes causal efficiency gains or mechanical enforcement.

# Guiding Principles

## Capability-Driven Assignment

Tasks should be assigned according to demonstrated capability rather than model popularity or availability.

Assignments should be supported by evidence recorded within the AI Capability Registry.

---

## Specialisation

Systems should perform the tasks for which they are best suited.

General-purpose use should be considered a fallback rather than the default.

---

## Independent Reasoning

Where independent judgement is required, participating systems should reason independently before viewing the conclusions of others.

Independent reasoning reduces confirmation bias and increases the probability of discovering hidden assumptions.

---

## Constructive Adversarial Review

Review exists to improve engineering outcomes rather than defend previous work.

Challenge should focus on assumptions, evidence and reasoning rather than individuals or systems.

---

## Human Accountability

Responsibility for engineering decisions remains with human participants.

AI systems assist decision-making but do not replace engineering accountability.

---

## Mechanical Verification

Where methodology can be enforced automatically, automation should replace procedural compliance.

Automation should reduce opportunities for predictable error rather than simply reducing effort. Verify permissions at the actual effect boundary, including indirect shell, filesystem and connector paths. A prompt convention, model-picker label, or accumulation of guards is not proof of containment; distinguish accidental-error prevention from protection against an adversarial agent. In particular, read-only review means no mutation of the target under review, not an inability to preserve a verdict through a separately authorized durable reporting channel. Select controls for the actual host and role; test denied effects and necessary allowed effects. Do not infer present enforcement from a historical harness configuration.

**Rationale:** Earlier OpenCode/Crosslink experiments exposed write-path bypasses, conflicting allowlists, drift across configuration layers, reviewer relay bottlenecks, and repeated instruction violations. Those results justify verifying actual boundaries, not reviving the obsolete guards. See the [historical harness decision and evidence guide](../historical/Harness%20Setup%20and%20Permission%20Design%20History.md) for source snapshots, review disagreements, rejected approaches and limits.

---

# Agents, Roles, Models and Consoles

## Agent, role and model

ASES is agent-oriented, not model-oriented. The following are ASES methodological terms; they do not prescribe an object schema or Kernel primitives.

| Term | Meaning |
| --- | --- |
| **Agent** | An explicitly identified functional participant that performs engineering work under assigned responsibilities and authority. Agent identity is the identity assigned to that participant, not the identity of its current Role, objective, Work Unit, Attachment Point, Model, Console or Execution. A role may also be fulfilled by a human participant. |
| **Role** | The function, responsibilities and applicable constraints assigned to an Agent. A Role is not an Agent instance, a model selection or a grant of authority. |
| **Model** | A replaceable reasoning engine powering an AI Agent. Model capability, version, configuration and provider/access route affect suitability and evidence attribution, not the Agent's identity. This is distinct from the ASES Execution Engine. |
| **Console** | The working interface through which an Agent receives relevant information, accesses supporting capabilities and interacts with the systems and participants needed to fulfil its Role. |
| **Execution** | A temporary, replaceable occurrence of work under a specific execution authority. See the [Kernel-0 Evidence Packet](../research/kernel-0/Kernel-0-Evidence-Packet.md#durable-work-and-disposable-execution) for the established Work Unit/Attachment Point/Execution distinction. |

An Agent may be named by its Role (Researcher, Builder, etc.); several Agents can share a Role or Model. Continuing the same designated participant preserves Agent identity; replacing the participant is a distinct decision even if its assignments, work or Model remain unchanged. Record the authorized continuation or replacement when material to attribution or independence; do not infer it merely from a shared Role, task, transcript, Model or Attachment Point. A compatible model can replace another without necessarily replacing the Agent. Neither Agent persistence nor model interchangeability guarantees retained hidden model state, equal capability, identical judgment or automatic migration. Independently recoverable work is a requirement of the established [Work Unit, Attachment Point and Execution boundary](../research/kernel-0/Kernel-0-Evidence-Packet.md#durable-work-and-disposable-execution), not a property conferred by Agent identity or Console availability. Work recovery and participant attribution remain separate obligations. A replacement execution must preserve continuing work identity, respect the applicable access and resource policy, and exclude superseded execution authority. Role assignment and agent continuity are distinct from authority at an actual effect boundary.

Evidence determines model/capability assignment. One Agent may fulfil multiple Roles where compatible with the work and independence requirements. Separate instances, contexts or models are required where the applicable assurance or isolation conditions require them; naming two roles does not establish independence.

## Console

A Console exists to make fulfilling a Role effective, efficient, verifiable and recoverable. It reduces incidental reasoning and coordination work without substituting for the Agent's scientific or engineering judgment. Its capabilities may include task-relevant context and evidence; available instruments and authorized operations; communication and handoff with other participants; verification results and limitations; and continuity and recovery. Shared capabilities may serve multiple Consoles.

A Console is role- and task-appropriate, not a required graphical interface, separate application, fixed toolset, prompt template, new database or authority service. It makes permitted operations convenient; it does not itself confer permission. The Orchestrator retains responsibility for caller-side resource, dispatch and execution coordination; actual effects use the applicable authorized controller and authority boundaries. Provide only what the role needs. The [task-scoped handoff method](ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md) governs the effective task view and recovery. A Console may deliver or support that view and provide access to instruments and other participants; the interface cannot substitute for missing required information. A human-facing Console does not confer approval authority.

## Orchestration roles

The following are principal functional roles for current ASES work, not an exhaustive role taxonomy, mandatory roster or pipeline. Specialist roles describe more focused responsibilities and may be assigned independently or in compatible combination; they do not require a fixed hierarchy. Caller and coordinator describe responsibilities in an actual launch or coordination task, not additional Agent identities. The Orchestrator exercises caller-side operational responsibilities within granted authority; Strategy and the human operator retain their respective decision responsibilities.

| Role | Responsibilities and decision boundary |
| --- | --- |
| **Strategy** | Maintains the parent objective, priorities, governing scope and conceptual direction; integrates evidence and dispositions of conceptual blockers; decides within delegated authority and escalates changes requiring the human operator. Shares scientific and engineering judgment with Researchers and Builders rather than prescribing every deduction or implementation choice. |
| **Researcher** | Conducts an inquiry within its authorized objective: formulates and challenges hypotheses, examines evidence, develops abstractions, derives and attempts to falsify claims, selects relevant successor questions and preserves the research position. Resolves practical obstacles; challenges fundamental premises rather than silently replacing them. Research is not merely bounded reconnaissance or execution of a frozen implementation plan. |
| **Builder** | Realizes the assigned behaviour, exercises local engineering and implementation judgment within requirements and authority, verifies actual effects, resolves practical blockers and preserves implementation progress. Escalates conceptual conflicts rather than silently changing requirements or the governing objective. |
| **Reviewer** | Independently assesses the applicable claim, design or artifact, seeks counterexamples and reports evidence and limits. The [review mode and verified provenance requirements](#review-modes-and-provenance) determine context, isolation and formal independence; a named Reviewer is not automatically independent. A recommendation is not authority to mutate, adopt or launch. |
| **Orchestrator** | Coordinates work, resources, execution routes, dispatch, monitoring, recovery, authorized stopping and handoffs. Exercises operational judgment without acquiring scientific or conceptual decision authority merely by coordinating execution. |

Requirements Analyst, Architect, Planner, Adversarial Reviewer, Synthesiser, Validator, Test Designer, Documentation Specialist and other specialist Roles remain available where useful. Strategy owns the disposition of conceptual questions within its delegated authority; Researcher and Builder own practical resolution within theirs. Human accountability, acceptance and required independent review remain unchanged.

## Role-specific Consoles

A Research Console is the Console specialization supporting a Researcher. It should make targeted evidence retrieval, mathematical instruments and counterexample search, experiment preparation, bounded handoff of separable obligations, and research checkpoint/recovery readily available where relevant and qualified. Preparation is not permission to execute. A Builder Console may offer source navigation, compilation, editing and testing; a Strategy Console may expose research synthesis and project decisions; a Reviewer Console may expose appropriately isolated evidence and validators; an Orchestrator Console may expose resource selection, dispatch and operational status. These examples describe intended support, not separate products or a requirement to implement every example. The [Researcher Harness project](../../tools/researcher-harness/PROJECT.md) is an experimental realization of research support, not the source of methodological definitions or proof that the proposed mechanisms are deployed.

---

# Human Roles

Humans provide responsibilities that cannot currently be delegated.

These include:

- defining project objectives
- evaluating trade-offs
- accepting engineering risk
- approving methodology changes
- validating research findings
- determining project priorities

ASES augments rather than replaces human judgement.

---

# Core Orchestration Pattern

The following progression illustrates separable engineering functions; it is not a mandatory pipeline. Choose the smallest relevant evidence-to-decision loop, repeat stages when evidence requires it, and omit stages that add no value for a bounded task.

```text
Objective
      ↓
Analysis
      ↓
Generation
      ↓
Independent Review
      ↓
Adversarial Review
      ↓
Synthesis
      ↓
Validation
      ↓
Approval
```

The specific capabilities assigned to each stage depend upon the evidence contained within the AI Capability Registry.

---

# Independent Generation

Where practical, important artefacts should be produced independently before comparison.

Examples include:

- architectural proposals
- implementation strategies
- threat models
- review findings

Independent generation reduces convergence upon shared errors.

---

# Comparative Synthesis

When multiple independent outputs exist:

- identify areas of agreement
- identify areas of disagreement
- investigate unsupported conclusions
- preserve minority viewpoints until resolved

Consensus should emerge through evidence rather than voting.

---

# Adversarial Review

Adversarial review is intended to discover weaknesses before implementation progresses.

Typical review objectives include:

- unsupported assumptions
- hidden dependencies
- architectural inconsistencies
- incomplete reasoning
- specification ambiguity
- unnecessary complexity

Successful adversarial review strengthens rather than delays progress.

**Experiment admission:** For new decision-oriented or exploratory investigations, apply the [canonical experiment and decision admission procedure](ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md#experiment-and-decision-admission). Necessity review asks whether the experiment changes a decision at proportionate cost, not merely whether its technique is sound. Routine authorized verification is not a new experiment. The canonical task-scoped method governs the procedure and exception boundary.

## Review modes and provenance

Choose the **review domain** (implementation, conceptual/ontology, security, necessity, abstraction or another relevant lens) independently of the **review mode**:

- **Exploratory design review:** challenge a still-fluid proposal, hidden assumptions, conceptual boundaries, unnecessary elements and alternative decompositions. Iterative critique and accumulated design context may be useful for design generation; an independent review of each question still uses a fresh identical-packet panel.
- **Post-build conformance/falsification:** test a frozen claim or invariant using the artifact, governing definitions/specification and explicit assumptions. Do not anchor reviewers with the builder's reasoning, preferred solutions, prior defects, peer conclusions or expected weak points. Previous reviewer conclusions are permissible only as indispensable historical context for a question relying on specific earlier decisions; include that minimal context identically for all members. Never expose current-panel peer outputs before independent completion. Use structurally fresh contexts and withhold peer outputs until independent findings exist; see the [Clean Room Execution Guide](Clean%20Room%20Execution%20Guide.md).

Formal independent review evidence in either mode requires verified provenance from a model family different from the artifact-producing family. This reduces correlated blind spots, but family difference alone does not establish contextual independence or correctness. Same-family task acceptance and mechanical verification remain useful and must not be counted as formal independent judgment. The caller determines eligibility using actual dispatch provenance; unknown provenance is unverified, and reviewers do not self-identify. Synthesize independent outputs against evidence, not votes.

**Model-diverse independent review is a per-question obligation.** Normally a minimum of three distinct eligible model families each reviews the exact same frozen prompt and artifact/document packet in a fresh one-shot clean room. Different questions, lenses, prompts, sources or revisions distributed across models are different reviews, not model diversity; counting them as one panel is a direct violation of the testing process. Three questions with three models require nine independent reviews, one full panel per question. Complete each panel before the next question by default. Exceptions require a specific documented operator-authorized reason and disclosure of lost assurance; partial/nonconforming panels are not completed reviews. Mechanical verification, routine acceptance, brainstorming and other tasks do not substitute for independent review. A preferred solution belongs in brainstorming, never an implementation-judgment packet. The coordinator follows the default five-step preparation, recovery, validation, evidence synthesis and delivery procedure in review-launch. Preserve disproved allegations: absence of confirmed obvious defects after adversarial challenge can be a desirable signal, not proof; unsupported allegations are not defects.

A conceptual review asks whether the right entities, distinctions, boundaries, ownership, lifecycle and relationships are represented. Use the smallest applicable canonical neighborhood. Exploratory critique may challenge canonical meaning; conformance uses the established definitions as the comparison baseline. Findings do not silently redefine them or grant mutation authority. This is a review lens, not adoption of the historical proposed specialist role or a requirement for a separate agent.

The [historical skill and review design record](../historical/Skill%20and%20Review%20Design%20History.md) preserves the two-mode derivation, rejected single-mode approach and benchmarking questions. The normal minimum panel size of three distinct eligible families per question is an operator-established testing requirement; model selection and any additional reviewers remain empirical routing decisions. Current launch mechanics and funding/permission gates live in the [review-launch skill](../../skills/current/review-launch/SKILL.md).

---

# Validation

Validation confirms that artefacts satisfy methodological requirements.

Validation should determine:

- evidence completeness
- reasoning traceability
- methodological compliance
- readiness for promotion

Validation differs from review.

Review discovers issues.

Validation determines readiness.

---

# Escalation

**Recover routine execution failures before escalating.** A failed run is evidence to investigate, not by itself a reason to end the turn or request operator intervention. Inspect the failure and actual external state, isolate the failing boundary, make the smallest justified correction and rerun when feasible within existing authority and resource limits. Preserve meaningful failed evidence; do not weaken the test, erase a material finding, retry an operation with uncertain side effects, silently substitute a route, or exceed an authorized attempt or spending limit. Recover by evidence and available authorized resources. Use execution limits only to guard a concrete problem; unusually long elapsed time or silence triggers inspection, not termination or restart by itself. Return control for a decision or modification only when further useful progress requires operator involvement; if a genuine blocker, unavailable capability or execution/turn limit prevents completion, report the precise unresolved state and recoverable next action. Report material results and acceptance failures, but do not make a recovered incidental failure a separate operator task. Apply the [current workflow orchestration skill](../../skills/current/workflow-orchestration/SKILL.md) for the operational procedure; project-specific safety and approval boundaries remain applicable.

When disagreement cannot be resolved:

1. seek additional evidence
2. obtain independent analysis
3. broaden capability diversity
4. involve human review
5. record unresolved uncertainty where necessary

Escalation should increase confidence rather than authority.

---

# Capability Selection

Capability selection should consider:

- demonstrated strengths
- known weaknesses
- failure modes
- context requirements
- cost
- latency
- availability
- interoperability

Selection should remain evidence-based.

---

# Context Management

Agents should receive only the information necessary for their assigned role and task through the effective task view. Available Console capabilities may support its delivery but never substitute for its required information.

Excess context increases cost and may reduce reasoning quality.

Context should therefore be:

- relevant
- sufficient
- traceable
- recoverable

---

# Evidence Preservation

Every significant engineering decision should preserve:

- supporting observations
- findings
- assumptions
- challenges
- validation
- rationale

Evidence preservation enables future review, learning and methodology improvement. Official current documents state the selected rule or decision, its concise rationale and the evidence limits; historical records retain the fuller reasoning, alternatives rejected by discussion or tests, source revisions and results. Do not treat those earlier alternatives as governing instructions. Follow the task-scoped method for final artifact homes and verified remote checkpoints.

---

# Workflow Evolution

Orchestration patterns are expected to evolve.

Changes should be supported by:

- experimental evidence
- repeated successful application
- measurable improvement

Patterns should not become fixed tradition.

---

# Relationship to Other Documents

The AI Evaluation Protocol defines how capability evidence is generated.

The AI Capability Registry records the resulting observations.

This document translates that evidence into methodological guidance.

The Methodology-to-Requirements Mapping derives implementation requirements from the orchestration principles defined here.

Execution Engine implementations are responsible for enforcing and supporting these orchestration patterns.