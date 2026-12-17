# Gas Town Deep Dive: An Architectural Archaeology: Qwen3.7-Plus Summary

## Executive Summary
This report interprets Gas Town as an empirical exploration of autonomous multi-agent software development: it argues that the system exposed real coordination and reliability problems, while accumulating machinery that Gas City later sought to simplify into a reusable orchestration substrate. The report compares that lineage with ASES/EDASES. These are the report’s architectural interpretations, not independently established findings.

## 1. The Core Insights of Gas Town
The report identifies five architectural lessons: make work state durable across disposable agent sessions; make executable state imply the next permitted action (GUPP); enforce mechanically what the execution substrate can determine instead of delegating it to an LLM watchdog; avoid spending model tokens on decisions available from explicit state; and distinguish durable, checkpointed workflows (Molecules) from ephemeral, high-frequency orchestration (Wisps).

## 2. Repository Archaeology & Chronology

### The Conceptual Lineage
The report dates the lineage as follows: Beads began in October 2025 as a Git-backed tracker for working memory and long-horizon tasks; Molecules followed on December 17 for sequential task breakdown; Protomolecules and Formulas on December 18–20 for reusable workflow graphs; Wisps on December 21 for ephemeral orchestration; and Gas Town v0.1 on January 2, 2026, packaging these ideas with Hooks, GUPP, and a role hierarchy. These dates and descriptions are reported chronology.

### The Accumulation of Machinery
The report describes successive additions for agent startup (Hooks, GUPP, sling, prime, nudges), liveness and recovery (Witness, Deacon, Boot), dispatch load (queues, schedulers, daemons), and state divergence (reconciliation and a Dolt migration). Its interpretation is that local remedies added further state and failure surfaces.

## 3. System Topology
The report models Gas Town as coupled work, assignment, execution, integration, and supervision layers: Beads/Convoys/Mail hold work; sling assigns it to a persistent Hook; prime/nudge reaches an ephemeral tmux/LLM session; Git worktrees isolate changes; and the Refinery integrates them. Deacon, Witness, and Polecat form a cross-rig to per-rig supervision hierarchy.

### State Boundaries
The stated divisions are Town Beads for cross-rig coordination and strategic issues; Rig Beads for project work and agent state; Git for canonical repositories, branches, and worktrees; and runtime state for sessions, model context, and injected hooks.

## 4. Failure Inventory & Emergent Complexity

### Key Failure Classes
The report catalogs split-brain representations (including an issue marked hooked while its wisp hook reference is null); failure to act despite assigned work; confusing process liveness with progress; recursive watchdog dependencies; unconstrained graph expansion that can turn a simple task into 17 sub-issues and endless documentation without advancing its objective; and completion claims unsupported by finished work.

### The General Principles Discovered
Its proposed principles are one authoritative representation per fact; separate assignment, execution, and completion; keep control-plane transitions out of LLM discretion; require externally observable evidence of progress; and make recovery idempotent and bounded to avoid crash-loop token waste.

## 5. The Evolution to Gas City & Orchestration v3 (O3)
The report presents Gas City as a simplified, reusable toolkit extracted from Gas Town, with the original role topology expressible as a `gastown` Pack configuration.

### The Six Primitives
The proposed conceptual primitives are Agent (who), Bead (durable work), Formula (workflow template), Rig (project scope), Pack (configuration/topology), and Event (observation).

### Orchestration v3 (O3) Corrections
The report describes O3 as a proposal addressing inherited boundary problems: make a Run the execution identity over a Convoy, since implementation may be parallel per bead while verification needs the combined convoy; let authors specify scatter/gather policies such as four of five reviewers passing; replace string metadata outcomes with typed dispositions; and use a typed, versioned agent capability interface inspired by LSP. These are presented as O3 design changes, not evidence of tested or adopted outcomes.

## 6. Lineage & Descendants
The report characterizes four descendants: Chainlink adapts Hooks to inject engineering constraints; Beads Lite retains a durable dependency graph using one JSON file per issue and is reported as 10x faster than the SQLite/JSONL sync-daemon design; H2 uses Beads but rejects deterministic workflow machinery in favor of scheduler-agent reasoning; and Multiclaude independently converges on JSON state, Git worktrees, a supervisor, and CI as a merge gate. These are the source report’s descriptions and performance claim.

## 7. Gas Town / Gas City vs. ASES
The comparison frames Gas Town/Gas City as assuming abundant inference and broad agent autonomy, with a universal bead substrate, persistence and retries, agent-based supervision, and substantial injected context. It frames ASES/EDASES as operating under a stated $10/month constraint with cheap or free models, authorized topology, separate Crosslink work, execution state, and Git, independent review and audit, infrastructure-based supervision, and context queried as needed. The report’s synthesis is that Gas Town explores the extent of autonomous machinery, while ASES asks for the minimum intelligence, context, and authority needed for trustworthy software with weak tools. The report contrasts the intended users: an expert engineer managing a dark factory in Gas Town/Gas City, versus a non-programmer needing verifiable, quality software in ASES/EDASES. This is a framing, not a measured comparison.

## Appendix: EDASES Research Questions & Test Programs
The report identifies six prospective investigations, not completed tests:

### 1. Authority Boundaries Comparison
Map Gas Town, Gas City, and ASES across graph, execution, verification, and enforcement authority; examine what is prevented mechanically versus discouraged by prompts.

### 2. Execution Trust & Substrate Restart Survivability
Evaluate thin CLI versus separate-process designs, including quota parking, doom-loop gap enforcement, and event attribution under harness restart conditions; determine what state must persist and what can be reconstructed.

### 3. Merge/Integration Queues & Stacked Diffs
Study Bors-style batching, GitHub merge queues, and stacked-PR systems (Sapling, Graphite, Treq), then design a possible ASES integration layer linking Crosslink dependencies to change queues.

### 4. Agent-System Fundamentals vs. Distributed Systems
Separate general distributed-systems problems from those changed by LLM workers and those specific to agent software engineering. The stated hypothesis to test is that LLM agent systems are conventional distributed systems plus a probabilistic participant prone to scope mutation and false completion claims.

### 5. The "Skeleton Factory" Thought Experiment
Reconstruct a minimum system using only Work Item, State Transition, Agent Session, Execution Evidence, Dependency, Artifact, Event, and Policy; prohibit Gas Town vocabulary and compare complexity with Gas Town to examine whether ASES reduces accidental complexity.

### 6. Gas Town → Gas City → ASES Divergence Map
Map where the lineages diverge across work graph, execution, scheduling, state, identity, Git, review, recovery, monitoring, permissions, context, persistence, and human authority.
