# ASES Research: AI Adversarial Reviewer Archetypes & Capabilities Analysis
## Mapping Cognitive Profiles, Strengths, and Key Discoveries Across Five Rounds of Systems-Level Audits

**Date:** 2026-06-24  
**Author:** OpenCode (Principal Architect)  
**Type:** Analysis, Synthesis  
**Status:** Complete  

## 1. Introduction

This dated analysis summarizes five consecutive rounds of blind, parallel adversarial audits of ASES’s Automated and Decoupled Documentation Process. It describes findings attributed to Gemini 3.1 Pro / Claude, Zhipu GLM 5.1, DeepSeek, and ChatGPT-5.5 / 1 / 2, and records the authors’ proposed capability-routing implications. The observations reflect this review set; they are not a general benchmark or current routing authority.

## 2. Reviewer Archetype Analysis

### 2.1 Gemini 3.1 Pro & Claude: The Systems-Integrity & Git Lifecycle Auditor

The analysis characterizes this reviewer group as strong on execution timelines, filesystem boundaries, and version-control lifecycles. Reported findings included orphaned files in `telemetry/processing/` after a crash, pre-commit compilation accidentally including unstaged working-tree changes (with reading from the Git index proposed as a remedy), nested-monorepo fallback paths creating redundant `.crosslink/` directories, and Python import-path failures in Git hooks.

### 2.2 Zhipu GLM 5.1: The Low-Latency Token Economist

GLM was characterized as performance- and token-efficiency-focused. Reported concerns were unbounded natural-language rationale and synthesis growth, holding a file lock during synchronous LLM calls, and requiring predictive rationales before work. The proposed alternatives were lock only while writing and derive rationales after execution from diffs and test traces.

### 2.3 Deepseek: The Low-Level Systems & Git Ref Specialist

DeepSeek was characterized as technically focused on Git internals and process semantics. Reported findings included the unavailability of a commit SHA during `pre-commit` (leading to a proposal to queue Git Notes in `post-commit`), risk of orphaning remotely pushed notes if the main push is rejected, fragile shell escaping when passing JSON to `git notes add -m` (with `-F <tempfile>` proposed), and deadlock from nesting non-reentrant locks.

### 2.4 ChatGPT-5.5 / 1 / 2: The Macro-Architect & Design Pattern Oracle

ChatGPT was characterized as strongest at architectural patterns, schema design, and scalability. Reported findings included the complexity of recreating transactions and crash recovery with separate JSON, JSONL, and lock files; consolidating this into SQLite (`crosslink.db`) was proposed. A lease/heartbeat model with owner PIDs was proposed for recovery instead of age-based timeouts. The analysis also reported that archive partitioning used the inserted record’s timestamp rather than the evicted record’s timestamp.

## 3. Adversarial Reviewers Capability Matrix

The source assigned the following relative scores for the five review rounds. These are author-reported historical assessments, not independently validated benchmark results.

| System Layer / Auditing Dimension | Gemini / Claude | Zhipu GLM 5.1 | Deepseek | ChatGPT |
| :--- | :---: | :---: | :---: | :---: |
| **VCS & Git Hook Lifecycles** | **98%** (Elite) | 40% | **95%** (Elite) | 70% |
| **POSIX Concurrency & Locking** | 85% | 75% | **90%** (Strong) | 80% |
| **Token Economics & Latency** | 45% | **98%** (Elite) | 50% | 60% |
| **Database & Schema Design** | 60% | 65% | 70% | **95%** (Elite) |
| **Local OS & File-system Quirks** | **90%** (Strong) | 40% | 85% | 70% |
| **Transactionality & Crash Recovery** | 80% | 50% | 85% | **95%** (Elite) |
| **Code Hygiene & Syntax Bugs** | **95%** (Elite) | 70% | 80% | 85% |

## 4. Key Takeaways for ASES Capability Routing

The analysis argued that reviewers found different classes of issues and that no single model identified even half of the critical vulnerabilities in these audits. It proposed routing Git, shell, and local-environment reviews to Gemini/Claude or DeepSeek; performance, token-budget, and telemetry work to GLM; and macro-architecture and database design to ChatGPT. It also cautioned against documentation overhead growing beyond system needs, citing database overengineering and pre-execution rationale requirements.

These are conclusions and recommendations from the dated ASES review, not evidence that the proposed designs were implemented or that the suggested routing was adopted. The source does not provide review artifacts, scoring methodology, or independent validation, so findings and percentages should be read as reported claims rather than reproducible comparative measurements.
