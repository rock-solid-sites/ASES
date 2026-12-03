---
title: Clean Room Execution Guide
version: 2026-12-04.1
program: ASES
layer: Methodology
document_type: Guide
status: Active
authority: Derived
canonical_repository: ases

depends_on:
  - AI Orchestration Guide
  - Documentation Standard

consumed_by:
  - skills/current/review-launch/SKILL.md

related_documents:
  - AI Capability Registry

supersedes: []
last_updated: 2026-12-04
---

# Clean Room Execution Guide

## Purpose

This guide describes how to obtain independent AI analysis when isolation from an existing conversational context is required.

A clean room execution aims to isolate reasoning from prior discussion, intermediate conclusions and unrelated repository history. This is an evidence obligation, not a guarantee from the name of a session or a prompt. Use the [current review modes and provenance](AI%20Orchestration%20Guide.md#review-modes-and-provenance) to choose when it applies.

---

# When to Use Clean Room Execution

Clean room execution is appropriate when:

* conducting adversarial reviews;
* evaluating independent reasoning;
* comparing multiple AI models;
* validating methodology;
* measuring capability objectively;
* investigating alternative architectural approaches.

It should not be used for routine repository maintenance where continuity of context is beneficial.

---

# Principles

A clean room execution should satisfy the following principles:

* independent context;
* reproducible inputs;
* explicit prompts;
* isolated reasoning;
* preserved outputs.

The objective is to maximise independent analysis. For independent review, use at least three distinct eligible model families per question in normal circumstances, each with the exact same frozen prompt and document/artifact packet and fresh one-shot context. Distinct questions require distinct complete panels; different inputs across models are not diversity and violate the testing process. See review-launch for exceptions, verified provenance and completion requirements.

---

# Required Inputs

Every clean room execution should define:

* the objective;
* the supplied documentation;
* the expected output;
* any evaluation criteria;
* any constraints.

Only task-defining material should be available to the reviewing model. For frozen-claim review this means the artifact, concrete claim, minimal canonical definitions/specification and assumptions; never include a preferred solution as guidance for implementation judgment. Preferred outcomes may orient brainstorming, which is not review. Zero process-history context does not mean zero task-defining context. Prefer structural isolation over instructions to ignore visible information; document any residual exposure.

---

# Isolation Requirements

The reviewing model should not have access to:

* previous review results, except minimal identical historical context indispensable to a question relying on specific earlier decisions;
* conclusions from other reviewers;
* repository history beyond supplied material;
* human interpretations not included in the prompt.

Independent reasoning is the primary objective.

---

# Execution Methods

Clean room execution may be achieved through any mechanism providing genuine contextual isolation.

Examples include:

* launching a new AI conversation;
* using an isolated background agent;
* invoking a model through a provider API;
* executing an external orchestration workflow.

The implementation mechanism is less important than preserving contextual independence. Verify actual context exposure, available tools, repository scope and the authorized route. A fresh chat, new process or sandbox label alone is not proof of independence or confinement. Use the current review-launch and agent-launch skills before actual dispatch.

---

# Tool Failure

If the preferred execution mechanism fails:

1. Inspect actual job/transport state; preserve completed work and meaningful failed evidence.
2. Classify the observed failure and what remains unknown. Unusual elapsed time or silence is a signal to inspect progress, not to kill or restart. Use limits only to guard an actual problem.
3. Recover missing work within existing authority and evidence, with the same model and frozen inputs in a fresh context if a new invocation is justified; do not duplicate live work.
4. Escalate only material unresolved blockers; do not invent an explanation or silently change model, funding, host or isolation. Collect all requested valid reports before synthesis, or explicitly disclose an incomplete panel.

Do not silently substitute an execution that violates clean room isolation.

---

# Native API Execution

Where repository tooling cannot provide isolated execution, direct invocation of an AI provider's API may be used only through an explicitly authorized route and within its verified funding and capability limits.

Typical workflow:

1. Obtain credentials from the configured execution environment.
2. Create a standalone script or workflow.
3. Supply only the intended review materials.
4. Execute the request.
5. Preserve the complete output.
6. Record the execution method for reproducibility.

Implementation details are intentionally omitted from this guide, as they are environment-specific.

---

# Recording Results

Each execution should record:

* execution date;
* model identifier;
* execution method;
* supplied inputs;
* prompt;
* generated output;
* reviewer observations.

This information supports reproducibility and later evaluation. Record artifact-producing and reviewer family provenance from trusted caller-side evidence, actual isolation/permission checks, source revision, report completeness and limitations. Preserve the verdict in the approved durable result channel; a nonempty final message alone does not establish durable delivery.

---

# Relationship to the Methodology

Clean room execution is an operational technique supporting the ASES methodology.

It is not itself part of the methodology, nor is any specific implementation technology mandated.

Future execution engines may automate this process while preserving the same underlying principles.

---

# Evolution

As orchestration tooling evolves, the mechanisms described in this guide may change.

The defining characteristics of clean room execution are contextual independence, reproducibility and explicit evidence—not any particular software implementation.
