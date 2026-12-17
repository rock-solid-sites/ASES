---
title: Prior Art Brief - EPIC 423 Support Systems
program: EDASES
layer: Implementation
document_type: Research Brief
status: Active
authority: Derived
parent_epic: "#423"
purpose: Operator-conducted external prior-art scan; agents must not duplicate this research via webfetch
---

# Purpose

This derived research brief documented an operator-conducted prior-art scan for support systems around fleets of LLM agents launched from a coordination CLI. Its evidence base was a five-agent freeze incident on 2026-08-23, attributed to four causes and recorded in issues #417, #419, #423, and #429 and their forensics comments. The brief set constraints of zero budget, machine-readable outputs for agent consumers, deployment on one Linux server, and resilience to monitor failure. It was intended to avoid duplicating research through agent webfetch; it did not report completed research or adopted designs. [Original lines 1–16, 56–57]

# Component 1 - Semantic liveness detection (the core problem)

The central need was to distinguish, within one minute, a healthy agent, one parked by rate limits with a known resume time, a dead output stream, and a repetition spiral. Only the spiral case was proposed for automatic termination. The brief observed that conventional supervisors such as systemd, monit, and pm2 detect process exit, while the incident failures involved live but unproductive processes. It identified shared-log signals—API error lines, silence, or repeated phrases—as potential evidence, not validated detection criteria. It asked whether log shippers or agent observability tools could detect runtime stalls or quota parking, and whether any framework exposed “quota-parked-until-T” as a first-class state. [Original lines 18–26]

# Component 2 - Continuous event-driven ingestion

A proposed replacement for polling was to follow the shared OpenCode log, attribute lines to agents, and send them to a classifier. Open questions included log rotation and attribution when multiple writers share a file, under a single-server, standard-library Python constraint. [Original lines 28–30]

# Component 3 - Repetition-spiral auto-kill

The proposed control would detect repeated phrases and terminate a spiral in roughly 90 seconds while avoiding false kills of legitimately verbose tasks. The brief called for comparison with LangGraph/LangChain iteration and recursion limits; it did not establish that the target or safeguards had been implemented or tested. [Original lines 32–34]

# Component 4 - Persistent status panel with lifecycle gates

The proposed panel would show each agent’s role, model, state, and age, with defined row-clearing rules: merged work would clear green rows, while frozen rows would remain until human decision. Click-to-intervene was deferred as a later possibility. OpenCode 2 UI capabilities and agent-fleet dashboards were research questions, not selected implementations. [Original lines 36–38]

# Component 5 - Dispatch declarations and plan linter

The proposal was to require dispatch declarations for estimated duration, planned units, and model provenance, then lint plans before launch for feasible commit cadence, valid dependencies, and appropriate task granularity. The brief cited a collator failure caused by inputs on unmerged branches as an example of a dependency problem such a check might catch. CI linting and Terraform validate-before-apply were comparison points, not adopted solutions. [Original lines 40–42]

# Component 6 - Human transition gates as popups

The proposal was to show a contextual native yes/no prompt for Git pushes and risky launches, instead of either blocking outright or allowing them freely. OpenCode permission prompts, GitHub Environment approvals, and LangGraph interrupts were listed for comparison. [Original lines 44–46]

# Component 7 - Session archive and wind-down protocol

The proposed archive flow was a weekly export of transcripts to compressed JSONL with an index, off-server synchronization through rclone to an unpinned provider, destination read-back verification, and pruning server copies only afterward. Restic/Borg restore verification and durable readable exports of LLM sessions were research topics. No archive workflow or backup result was reported as adopted or verified. [Original lines 48–50]

# Cross-cutting research questions

The scan asked whether prior work covered LLM-session-aware rather than process-level supervision, machine-consumable status displays for agents with token budgets, parked-versus-dead monitoring in retry libraries, and silent-freeze detection in the MAST/AdaMAST/ATLAS corpus. These were open questions; the brief supplied no findings answering them. [Original lines 52–57]
