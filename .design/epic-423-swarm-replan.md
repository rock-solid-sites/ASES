---
title: EPIC 423 Remainder - Swarm Re-plan
program: EDASES
layer: Implementation
document_type: Design
status: Proposed
authority: Derived
parent_epic: "#423"
consumed_by: none (context document; executable companion: .design/epic-423-swarm-plan.md)
---

# Purpose

This proposed plan organized the remaining work for EPIC #423 as a gated swarm. Its ordering principle, attributed to the operator on 2026-08-23, put documentation-integrity infrastructure before all other phases because stale documents could propagate prior failure classes. The executable phase structure was assigned to `.design/epic-423-swarm-plan.md`; this document was context, not an execution record.

# Surfaces (classification axis)

The plan distinguished three surfaces: S1, OpenCode 2 TUI (`opencode2`, `@opencode-ai/cli` beta); S2, the pp3g fork CLI 1.18.13 (the wrapper target); and S3, the crosslink-fork CLI coordination layer.

# Phase DIS - Documentation Integrity System (gates all other phases)

DIS was proposed to defend against four staleness classes observed on 2026-08-23: phantom file targets, phantom section citations, self-declared-stale snapshots, and claims that differed by surface. Its initial spike (D0a) would extract a document graph from existing frontmatter conventions and scan citations across `docs/`, `.crosslink/knowledge/`, wrapper scripts, and configs. Acceptance required flagging all four cited cases: a missing `.crosslink/knowledge/opencode-fork.md` target cited by the wrapper; `permissions.md` declaring itself stale; stale Git claims in auditor kickoff text; and the knowledge page `crosslink-subagent-orchestration.md` using H2 phase headers where the installed fork parser required H3 groups nested under an H2 Requirements section. Missing any case meant redesign before proceeding.

The other proposed components were V1, validating that cited paths and sections resolve; V3, recording last-verified stamps and marking dependent documents stale when a source changes; a consult gate associated with issue #387 before dispatch, config changes, or merges; and V2, tracing derived claims to canonical parents, with possible lag while frontmatter coverage remained incomplete. The exit condition was V1 and V3 live with the four acceptance cases passing, plus V4 designed with an implementation ticket. G1 required a reviewer verdict on DIS artifacts. These were proposed criteria, not evidence that the validators were implemented or passed.

# Track M - Server Migration Readiness (parallel-account build to jork)

The migration proposal favored building a parallel environment and cutting over rather than renaming in place. It assigned path updates to `projects/server/migration-handoff-summary.md`. M1, a path-dependence checklist, depended on R1's hardcoded-path inventory. M2 would verify continuity of the signing and identity chain for issues #22–#25. M3 would add database, cache, and tmux-boundary notes to the runbook, informed by R0d storage findings. M4 would recommend cutover timing after wave completion and R0d.

# Phase R0 - Foundation Probes and Inventories

R0 proposed an inventory and drift check of the tools repository against `TOOLING.md`, classifying items as current, future, or orphaned; this would feed consolidation analysis for #354 and locate or schedule reconstruction of the fork-restoration runbook. Other probes covered whether the coordination layer could drive v2 binaries headlessly (R0b, gating all retirement logic), credential and configuration sharing risks (R0c), and each binary's storage retention and growth semantics (R0d, informing #419-A timing).

R0e proposed reconstructing the fork runbook using the EPIC #396 session-archaeology method, including unioning tool indexes from both stores. The document cited issue #261 as a precedent for verbatim extraction. The deliverable was to recreate `.crosslink/knowledge/opencode-fork.md` and repair the wrapper pointer. G2 required findings with disciplined claims and routing unknowns to R2 tickets.

# Phase R1 - Tooling Inventory and Classification

R1a proposed classifying every custom tool by surface (S1/S2/S3) and condition (working, suspect, broken, or superseded), with a hardcoded-path column to feed M1. R1b would map every open issue to affected surface and retirement relevance, and identify close candidates. The plan said partial work had already been delivered through issue #432 and should be consumed and extended, not repeated. Issue #420's W2 staleness baseline was a prospective input when available. The exit condition was a committed matrix with unknowns routed to R2; G3 required reviewer judgment and conversion of unresolved questions into probe tickets.

# Phase R2 - Regression Probe Suite

R2 proposed behavioral parity probes against v2 using the fork-delta matrix in #427: idle-guard equivalence (P0a, D2), consumption-deadlock pattern (P0b, D3), non-SSE body deadline (P0c, D1), and bounded-retry semantics (P0d, D4). Results would be entered into #427 as `v2-equivalent-present`, `absent`, or `partial`. Additional proposed probes covered timeout-schema survival on S1 under provider schema redesign (P1); S1 write-path exposure given the guard's absence (P2); project-level Markdown-agent discovery in v2 (P3); hot-reload scope for definitions and registry, with permissions described as already confirmed live (P4); database-path override existence in either binary as a #419-C precondition (P5); catalog-source parity among models.dev, Zen API, and the S1 picker (P6); and V4 implementation and integration across dispatch surfaces (P7).

The plan called for scripted probes under `tools/probes/`, argument-supplied paths to avoid hardcoding and support migration, claim-disciplined results, and scratch files only under `/tmp/opencode/`. G4 required reviewer judgment; failures would be triaged into fix tickets with tiered verification assignments per `docs/ORCHESTRATOR.md`. These were standards and intended probes, not reported results.

# Phase R3 - Fork-Necessity Verdict Closeout

R3 would combine R2 parity results with the #427 matrix and issue a per-delta verdict of retire, keep, or conditional. If retirement proved viable, the plan called for a retirement runbook to replace the missing `opencode-fork.md`; otherwise it called for a keep decision with dated reevaluation triggers. It also left the #419-A merge strategy unresolved between freeze-then-merge and a periodic schedule. G5 was a post-hoc audit of both outcome and process, described as Phase-2 style.

# Swarm Parameters

The plan gave six hours as a total budget guide and required phases to run sequentially, allowing parallel work only within a phase. Models were to be selected at dispatch time under Mandatory Rule 5, with no model pins in this document. It proposed a pre-positioned auditor for each phase, able to nudge through comments, while stop/intervene authority remained with the orchestrator. Work was to reference EPIC #423 and sub-issues, with issue IDs cited in commits. These parameters describe the proposal, not proof it was executed.
