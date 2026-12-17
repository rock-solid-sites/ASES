---
title: IF-003 — Live design collaboration and visible progress
version: 2026-12-17.1
program: ASES
layer: Research
document_type: Research Finding
status: Draft
authority: Derived
canonical_repository: ases
last_updated: 2026-12-17
---

# IF-003 — Live design collaboration and visible progress

Date: 2026-12-15. Perspective: operator; sanitized paraphrase of a project retrospective. Systems: live UI preview, design workflow and coordination. Tags: interaction, discovery, epistemic. Source: private project failure index, retained by owner; full raw trace not reproduced publicly.

## Experience and observations

The operator wanted to design one page at a time by seeing changes directly in a running private preview. A broad delegated task and investigation of execution environments displaced that interaction. The operator repeatedly observed the old rejected interface. Approximately 70 minutes elapsed from the implementation request to recorded non-delivery; no new visible candidate, source checkpoint or preview revision from that iteration. This is an elapsed interval, not a measured token or compute cost. A prior prototype already existed.

The central usability problem was not lack of an elaborate design plan, but inability to make one meaningful change visible to the human while preserving the agreed collaborative workflow. A browser-control prerequisite was incorrectly introduced despite the existing preview path. No evidence establishes a general UI-specific reasoning deficit.

## Candidate improvement

Use the existing live preview and a narrowly scoped visual delta, preserve native behavior and feedback cycle, make actual served revision visible, and verify the owner can observe the change before treating the iteration as delivered. Compare time to first useful inspectable change, source/artifact lineage, correct treatment of existing design decisions and operator interventions. A successful build or worker activity alone is not visible delivery. Do not introduce a new preview service where the existing one works.

Disposition: existing incident documented; design owners should consider the feedback when selecting live collaboration and preview controls. No implementation or controlled improvement result in this entry.
