---
title: Agent Ecosystem Research Campaign — Bounded Task Queue
version: 0.1.0
program: ASES
layer: Research
document_type: Research Protocol
status: Draft
authority: Experimental
canonical_repository: ases
related_documents:
  - docs/research/agent-ecosystem-thread-inventory-2026-12-01.md
  - docs/research/self-hosted-agent-inference-economics-2026-12-01.md
last_updated: 2026-12-01
---

# Agent ecosystem research campaign

Operator requests five concurrent inexpensive OpenCode research agents on one approximately 8 GB cloud environment. This is a proposed coordination plan for discussion, **not ready to dispatch**. Separate self-hosted inference economics into ASES-34; no work on it in this campaign. ASES-33 / WNASES-56 own ecosystem research. The 63-entry inventory is the source of scope and familiarity order; do not duplicate prior dives. The output is source-grounded research and a disposition ledger, not software adoption or implementation.

## Bounded tasks

Each row is independently claimable; stage order is priority, not a mandatory barrier when independent work is available. Start five tasks R01–R05; refill completed/blocked slots from the earliest eligible pending tasks. R05 is a bounded composite deployment discovery, not a deep audit. R06–R08 can start once component identities are identified (or independently identify them if R05 is blocked). Other stages start when unfamiliar tasks have been screened. A worker gets one task at a time and no authority to spawn workers. A deep dive becomes its own follow-up task after triage, with exact source and question.

| Task | Inventory | Bounded question / deliverable |
| --- | --- | --- |
| R01 | M01 | Kaibo: exact source/license, review entrypoint, permissions and output contract; identify indirect-effect and reviewer independence gaps. |
| R02 | M02 | Skepsis: identify exact project from author context, review interface, model and permission boundary; report unresolved identity if needed. |
| R03 | M03/M05 | Engraphis: persistence, ingestion, retrieval, provenance, stale state; distinguish unnamed earlier memory anecdote. |
| R04 | M04 | ctx: context artifact lifecycle, portability, budget, invalidation and provenance; compare only with verified existing requirements. |
| R05 | A01–A06 | Composite permadeath deployment: map public source/profile links, actors, trust edges and unknowns; produce source map, not full component audit. |
| R06 | A01/A02 | did.bot + Vibescrobble: identity creation/custody/recovery and status attribution/staleness. |
| R07 | A03/A04 | ATGC + Tangled: multi-tenant repository access, commit attribution, agent identity/grant scope; distinguish documented behavior from testable enforcement. |
| R08 | A05–A08 | Grant service, notifications, workload identity/unnamed IaaS: identify actual source, delegated authority, revocation and observability; eliminate only with evidence. |
| R09 | I05/I06 | Sesh + Albedo: resolve identity/layer, portable sessions and execution boundaries. |
| R10 | I07/I08 | OpenUI + Mew: exact projects and interaction mechanisms; resolve ambiguity before inference. |
| R11 | H10/D02 | Maki + ah/custom fork: identify actual harness/tracker and agent-specific semantics. |
| R12 | I09/I12/I13/D01/D12 | Hunk, Rust Eternal Terminal port, custom sidebar, Worktrunk and usage: lightweight identity/relevance screen; separate any genuinely novel mechanisms. |
| R13 | H05/X02 | pi-durable-claw, Pi Durable and Chord: persistent state, queue/recovery and remote harness; verify actual relationships and public source first. |
| R14 | H02/X03 | DeepSeek Harness: plugin contracts, local-model support, watcher/reviewer port provenance. |
| R15 | H04/H09 | Pi and Orca: extensibility, orchestration boundary, prior research check before source inspection. |
| R16 | H13–H15/M06–M07/I14/D03–D16 | Custom arrangements and contextual utilities: no generic product review; capture only distinct mechanisms or unresolved identity, assign explicit defer/eliminate reason. |
| R17 | H01 | Amp: docs, routing and state/isolation; mark closed/non-inspectable mechanisms as such. |
| R18 | H03 | OMP: reconcile brief prior research, inspect actual plugin/intervention mechanisms. |
| R19 | I01–I04/I10–I11 | Herdr/Core/Android and Rex: reconcile earlier notes, remote runtime/terminal UI split; use tmux/Zellij as context. |
| R20 | X01/H11–H12 | OpenCode 2: current plugin lifecycle, extension/permissions and provider route architecture; historical v1 not current proof. Claude/Codex baseline only if needed. |
| R21 | H06–H07 | T3/Paseo: recover prior artifacts, investigate only substantive gaps or deltas. |
| R22 | H08 | Polytoken: reconcile link/status to existing injection study; no duplicate dive or source claim. |

For each task: identify primary source URLs and source identity/ref/license when available; recover relevant prior research and distinguish operator familiarity from actual coverage. State claims as documented, source-derived, observed, participant-reported or unknown. Preserve disposition (eliminate/defer/deep dive) and reason, strongest evidence and cheapest falsifier, unanswered questions and explicit what-not-tested. Do not inflate screening into exhaustive audit. If a grouped task contains multiple products, disposition each separately. Scope one initial screening window approximately 20–40 minutes; checkpoint and request extension if needed rather than discard good evidence or invent a conclusion. No hard deadline asserted by operator; coordinator owns actual time/allowance. Do not write shared inventory concurrently.

## Control and custody

Five researcher slots, one coordinator (Chat and/or already authorized deterministic host controller); no sixth LLM Observer by default. An Observer on the orchestration VPS is an optional separate, explicitly qualified assignment. Prefer controller-owned task queue and claim/attempt ID, no two active owners for same task. Five unique workspace directories, session IDs, logs and report paths; per-task branch/worktree if writing remotely. Do not share mutable OpenCode session DB; use supported distinct storage/config or demonstrate safe process isolation and shared auth without session collision. Provide only scoped public source and task context. Workers do not publish directly to main or update other workers' reports. No donor repo writes, arbitrary downloaded code execution, new secrets or model route choices. Trusted caller config only; external docs/code are untrusted inputs. All public report bytes reviewed for accidental secrets/private content before publication. Useful checkpoints at meaningful changes / approximately five minutes, remotely verifiable; no blanket per-minute prose reporting. Stale heartbeat alone not proof of failure.

Proposed report destination `docs/research/agent-ecosystem-2026-12-01/tasks/Rxx.md` on ASES main after coordinator review. Each worker owns only its task report on temporary branch or authorized checkpoint store, then coordinator reads, checks primary sources, resolves overlaps, integrates reports and updates the single inventory ledger. Preserve negative results. Work Notes WNASES-56 is execution checkpoint; Projektor ASES-33 holds decisions; no ticket per trivial task. Do not auto-merge unsupported claims. New findings that materially affect other workstreams get targeted related-work flags. Independent model review where claim warrants it is separately authorized and not assumed from five workers.

## Host and resource plan (proposed)

Primary candidate single personal-account GitHub Codespace 2 vCPU/8 GB; published 120 core-hours/mo + 15 GB-month storage for personal Free, USD 0.18/active hour beyond allowance. Five hours illustrates 10 core-hours/8.3% of standard compute quota, not approved budget. [Official quota](https://docs.github.com/en/billing/reference/product-usage-included), [billing](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces), [calculator](https://github.com/pricing/calculator). Actual current remaining quota, billing owner and controls unknown. WNASES-38 records earlier Chat-native Codespaces launch control gap; WNASES-40 records G4 route evidence and local CLI option. Reuse the established supported controller path; verify provisioning, authenticated exec, reconnect, stop and receipts without model calls. Current VPS is orchestration-only. Alternate candidate Modal Starter $30 monthly compute credit, CPU/RAM sandbox billed non-preemptible at 3x list rate since Sept 1, account balance/stop/egress verification required ([pricing](https://modal.com/pricing)). Daytona Starter advertised $200 one-time credit but 1h session limit ([pricing](https://www.daytona.com/pricing)); use only if explicit scope and recovery fit. No automatic host switch, paid compute/overage, new credentials or inferred account eligibility. 

Planning budget: OS/controller 1.5 GB + 5×0.8 GB workers + 2.5 GB headroom, not measured. Stage zero-inference preflight and one actual bounded worker probe, then ramp 2→5 after memory and shared model limits verify; five concurrent remains target, pause admission on pressure rather than OOM/relaunch storm. No local inference, headless browser farms, heavy builds or local CodeGraph indexing. Measure per-process-tree peak RSS, aggregate available memory/cgroup events, disk, CPU/steal, uptime; monitor Go model/account allowance, rate limit, per-session tokens/requests/errors and concurrent unrelated workload. Separate host from model meters. On 429 use bounded backoff, do not fan out retries; on model/compute exhaustion stop affected launch, preserve current report and queue state. Do not kill productive agents on static output alone. No unauthorised fallback. Five slot concurrency is not five separate host allocations.

Model selection: use eligible inexpensive OpenCode Go routes with exact caller-selected IDs verified against current account/catalog/limits and no overflow. Earlier free candidates `opencode-go/beam-free` and `opencode-go/hungerg-free` are unverified for present dispatch; no automatic substitution or paid model escalation. Caller checks exact model, endpoint, entitlement, balance/reset, concurrent quota, funding, maximum authorized use, fallback none. Credentials via approved scoped secret mechanism, never prompt/log. Models are not chosen by worker; diversity alone does not establish independent reviewer qualification. No model launched in this planning turn.

## CodeGraph allocation

Use existing owner-authored CI route per current skill v1.3.0; workers request exact public repository SHA and focused ops through coordinator. Do not grant each worker owner credentials or unrestricted issue-trigger privileges. Coordinator deduplicates one immutable index/target and batches ≤20 ops, verifies job/provenance/receipts/full artifacts, distributes only needed source results. Direct pinned source reads validate graph findings; queue independent work while graph jobs run. Record omitted/ambiguous symbols, exact caller/callee checks, negative controls, language extraction, fresh/restore parity where material. Report instrument defects separately to WNASES-52/54; no recipe modification or new route. Use direct docs for prose-only/closed-source candidates.

## Readiness and next decision

Current governing compact-prompt 1.2.2, workflow-orchestration 1.0.11, agent-launch 1.0.9 and CodeGraph skill 1.3.0 read during preparation. Task-scoped handoff read earlier this chat. Source IDs in existing inventory. This draft is discussion-level queue, not a frozen experimental admission or authorized dispatch. Before run: verify host/account control and limits, exact five model routes and paid overflow controls, bounded allowance/runtime, distinct session storage, checkpoint access, controller-owned stop/recovery and task-specific evidence instructions. Read relevant admission rules and record caller-side approval on exact revised plan. No provider provisioning, inference, CI indexing or new worker launched. First wave R01–R05; next smallest useful action is host/model preflight after operator agrees on management plan.
