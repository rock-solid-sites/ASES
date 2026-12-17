---
title: Decisional Provenance Design Lineage
program: EDASES
layer: Research
document_type: Synthesis
status: Historical
authority: Derived
canonical_repository: edases
last_updated: 2026-12-17
---

# Decisional provenance design lineage — June 2026

Historical research synthesis, not an implementation specification. It preserves the competing designs and reasoning behind the [architectural pivot](Research%20Synthesis%20-%20Architectural%20Pivot.md). The governing ASES decision is the [Task-Scoped Information Architecture ADR](../../architecture/Task-Scoped%20Information%20Architecture%20Decision%202026-11-21.md), with operational guidance in the [Task-Scoped Information and Handoff Method](../../methodology/ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md).

## Why the design changed

The original objective was durable, auditable reasoning with small task context and low agent friction. Review exposed a tension between local transactional state, concurrent workers, mutable commit identity and distributed synchronization. The v9 documentation-process plan proposed global state isolation, a nonblocking post-commit queue, pre-push processing, indexed audit and compilation gates. Its "approved for swarm" label was plan approval, not proof of implementation. The SQLite alternative consolidated queue and indexing operations but could not by itself eliminate distributed authority, availability or reconciliation failures. No matching implementation filenames for the proposed decision I/O, queue processor, decision schema or decision store were found in the December 17 current public tree; this does not settle all implementation history.

| Historical proposal | Intended advantage | Objection or unresolved limitation |
| --- | --- | --- |
| CQRS, immutable event files and local SQLite cache | Local transactions, bounded context and derived indexing | Detached processing can stall or fail silently; write contention, missed linkage and recovery remain. |
| Append-only JSONL, atomic replacement and union merge | Text portability and fewer local components | Concatenation is not reconciliation; duplicate, order and fragment-boundary hazards; pre-push amendment can change the intended outgoing commit identity. |
| Two-event mapping | Separate decision creation and later commit-binding event | Binding can remain incomplete; commit identifiers change under history transformations. |
| Synchronous post-commit amendment | Attach compiled provenance immediately | SHA changes, recursion, watcher and CI races. |
| Separate provenance commit | Avoid amendment | Split code/evidence transaction and noisy history; does not establish reasoning correctness. |
| Co-staged immutable event and change; disposable read projection | Link artifacts in the same snapshot; avoid mandatory local daemon | Co-staging does not prove decision identity, completeness or semantic truth under arbitrary selective edits, squash, revert or cherry-pick. Indexes are derived, not authority. |

The five-round review synthesis reported agreement on flaws in the initial two options and divergent remedies. Gemini's separate reviews favored co-staging and ephemeral read projection as the response to the pointer paradox. Their statements of mathematical immunity are historical claims, not established guarantees for arbitrary workflows. The alternatives and failure analyses are retained as standalone research records, not as required protocols.

## Reframing the research question

The original June synthesis attributed four distinct review directions: Claude emphasized mechanical enforcement and a CLI/GUI; ChatGPT emphasized assumption drift, context loss and reasoning continuity; DeepSeek emphasized adoption friction and robust, simple execution; GLM5.2 emphasized abstraction mismatch. These were reviewer positions, not consensus that any specific tool, layer or causal explanation had been demonstrated.

The important change was from preserving commit-level audit trails to preserving engineering reasoning: source, observation, finding, decision, constraints, uncertainty and evidence. The fresh-agent reconstruction incident supported a distinction between plausible retrieval and readiness to act; it did not establish a universal cause or mandatory dedicated epistemic-validation subsystem. EDASES research, ASES methodology, requirements and execution implementation consequently have distinct responsibilities. Preserve meaningful reasoning at authorized durable destinations and assemble task-scoped views from relevant sources; do not require any particular database, graph, schema, Git history or bootstrap machinery merely to preserve that reasoning.

## Evidence boundaries

Source documents: architectural brief; v9 documentation-process refactor; native SQLite proposal; dual-architecture specification; multi-review synthesis; two standalone Gemini reviews; original June pivot synthesis. Exact originals are retained separately in the historical research collection. Historical activity records in [Stage 3 cross-reference](../ases-stage3-crossref.md) report drafting and review activity, not deployed acceptance. Raw reframe conversations and multi-review bundles have a separate disposition; they are not copied into this research summary. The current methodology and requirements retain authority independently of this historical lineage.
