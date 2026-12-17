---
title: Projektor Mobile Project Workspace — Project-Local Trial Plan
program: ASES / EDASES
layer: Implementation / Research Feedback
document_type: Project-Local Experimental Plan
status: Draft
authority: Experimental; not adopted ASES policy
date: 2026-11-05
depends_on:
  - docs/proposals/2026-11-02-testing-debugging-ontology/README.md
  - docs/proposals/2026-11-02-testing-debugging-ontology/testing-and-assurance-method.md
  - docs/proposals/2026-11-02-testing-debugging-ontology/debugging-and-fault-isolation-method.md
  - docs/proposals/2026-11-02-testing-debugging-ontology/upstream-change-awareness-addendum-2026-11-02.md
---

# Projektor mobile project workspace — bounded trial

## Local reconciliation: workspace trial and subsequent evidence (2026-11-26)

The November 5 plan remains a preregistered project-local trial, not current operational guidance or adoption of the draft ontology. Subsequent use separates roles: Projektor for human planning, priorities, dependencies, and decisions; Work Notes for agent operational state and recoverability; Git repositories for durable technical artifacts and evidence. The [current task-scoped method](../../methodology/ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md) governs ASES only. Human and agent trackers remain distinct record authorities even when they use similar technology.

| Original trial criterion | Later evidence and remaining boundary |
| --- | --- |
| Hosted use and authenticated access | ASES-4 reports deployment, authenticated reads, a weekly status wiki page, 13 issues, and independent relisting (Nov. 15). Later coordination retrieved and updated records with readback. This supports actual API use, not the original paired phone/browser/API acceptance or permission matrix. UI search/activity, cross-session OAuth, and specific mobile workflows remain unqualified. |
| Workspace identity and authorization | PJDEV-10 diagnosed duplicate project slugs across workspaces: the workspace-qualified API refused a foreign project ID, while the frontend discarded context. The tracker is Done, but its body records diagnosis/API tests only, with no patch or deployment. A restricted-member test is absent from the Nov. 10 relationship sample. PJDEV-22 tracks recurrent OAuth prompts; a working connector does not prove durable sessions or root cause. |
| Mobile workspace, graph, timeline | Local Graph/Timeline prototypes and user acceptance feedback appear in the Nov. 13 assessment and PJDEV records. Native shell/navigation, mobile controls, hierarchy, and lifecycle-event semantics remain separately tracked. Static/mock browser tests are not authenticated live acceptance. Latest deployment and source portability are unverified. |
| Preservation and upgrade | PJDEV-26 remains todo. Dated observations include deployed v0.9.1 versus upstream v0.11.1–0.11.2, a Worker MCP-anchor issue, and Graph/Timeline shell failures; a clean rebuild/import was proposed. No independently verified clean-store restore, compatible import, rollback, or current deployed version was recovered. The [customization method](../../methodology/Software%20Customization%20and%20Upstream%20Compatibility%20Method.md) guides compatibility decisions, not automatic upgrades. |
| Cost and infrastructure | Nov. 5 account inventory, Workers/R2 conditions, and the zero-additional-cost target are dated preflight inputs. Actual use does not establish free-tier headroom, current entitlement, invoice reconciliation, or controlled VPS-outage behavior. The documentation reconciliation explicitly excluded refreshing billing or provisioning infrastructure. |
| Selective knowledge and conversation references | PJDEV-6's seven-entry source-linked topic sample, three addressable draft topic pages, and PJDEV-2's read-only relationship traversal show bounded navigation. The source scratchpad is not a canonical topic registry. Conversation classification is distinct from lossless automatic source acquisition (ASES-1). No full semantic graph, mass import, automatic sync, restricted-user authorization, or complete topic-registration acceptance follows. |

The Nov. 10 relationship baseline observed direction inversion, cross-project issue links, wiki-ref attachments, and backlinks within the authorized workspace; it did not test a second permission-limited identity. Preserve exact source relationships and treat views as derived; a topic pointer alone does not require a generic edge table. The [early research topic disposition](../../../future-research-topics/README.md) and optional ASES-5 relationship projection have separate scopes. Work Notes reassessment aligns Chat entrypoints and per-turn material-change routing with the canonical method, but does not establish mechanical enforcement or replace project-specific rules.

**Disposition:** Actual use and bounded read/write/navigation evidence exist; full P0–P6 acceptance was not demonstrated. Retain the plan as history and use remaining discriminators only in their owner tasks. Projektor Development owns product/upstream/deployment and UI acceptance; ASES owns its source authority and optional retrieval/relationship research. The reconciliation authorized no new tests, deployment, upstream survey, billing check, or Actions. No second tracker, universal project graph, private conversation-source copying, Crosslink restoration, or automatic execution of old trial steps is established. Evidence cited in the original record: ASES-4, PJDEV-2/6/9/10/14/19–22/26, Nov. 10 baseline and topic sample, and Nov. 15 status review. The owner fork/deployment repository was not located in bounded connected GitHub searches; current source/production identity remains unverified. Source cutoff: [58088846](https://github.com/rock-solid-sites/ASES/tree/58088846b397ad052134bfed92592884ad1f9830).

## Authority and scope

This was a project-local experiment plan, not ASES-wide adoption of the draft testing, debugging, or ontology roles. The Nov. 2 method bundle was proposal-only. The document established no Projektor installation, Cloudflare deployment, permission change, provider billing activation, Crosslink migration, or global methodology promotion.

The original operator goal was a reliable, self-hosted/open-source, iPhone-usable project workspace at **$0 additional cost**, independent of the development VPS, for project knowledge, plans, milestones, scheduling, funding applications, and cross-project conversation references. FlareMo was a separately planned small shared-notes app for two people. Git repositories and Crosslink remained authoritative for engineering artifacts and execution.

The candidate was [TAJD/projektor](https://github.com/TAJD/projektor), a MIT-licensed Cloudflare Workers tracker/wiki with REST and MCP surfaces. Proposed deployment used a pinned public release in a private config-only repository, isolated Cloudflare Workers/D1/KV/R2 resources, and Cloudflare Access.

## System-of-record boundaries — do not silently collapse

| Information | Initial authority | Proposed Projektor role |
| --- | --- | --- |
| ASES methods, source, verification evidence | Git repositories and retained original artifacts | Links and summaries; upstream edits only through existing review/push workflow |
| Engineering execution, agent lifecycle/sessions | Crosslink, work-unit implementation, or resource solver as applicable | Portfolio plans, dependencies, milestones; issue status is not execution or settlement |
| Accounts, quotas, allowances, estimated/measured spend | JSON resource/account registry and solver | Links to resource records, not a second balance authority |
| Funding opportunities/applications | Trial Projektor record during evaluation | Candidate tracker for program, track (ASES/HMS), eligibility, deadline, verification date, round, requested/actual award, and next action |
| Conversations | Original archived chat JSON/export where available | Stable references, summaries, decisions, and many-to-many project/topic associations; no per-project raw archive duplication |
| Everyday shared notes | FlareMo candidate, independently tested | Outside this trial |
| Hosted project state | Isolated Projektor D1/KV/R2 if provisioned | Disposable until export/restore acceptance |

Research provenance was to distinguish user-supplied fact, source inspection, test observation, interpretation, recommendation, and authorized decision.

## Upstream reconnaissance and cost preflight

Before any source edit or deployment, the plan required recording the pinned release/tag and archive digest, latest release/mainline and relevant issues; inspecting the release's Wrangler template, migrations, bindings, API/MCP tests, access settings, and scripts; and checking account entitlements and resource requirements. The Nov. 5 read-only inventory found one existing ASES D1 database, six Worker scripts, zero KV namespaces, and zero R2 buckets. The ASES scheduler database was not to be reused.

R2 required subscription checkout even for included free usage; zero buckets did not establish whether the subscription was active. Billing activation or a paid plan conflicted with the $0 target absent a separate decision. Workers Free had a 10 ms CPU budget per HTTP invocation and other product limits, so free-tier fit required measurement against the pinned release. A newer `scripts/release-assets/wrangler.example.toml` included two KV namespaces, a rate-limiter SQLite Durable Object, and a separate optional realtime DO. Current Cloudflare documentation cited in the plan said SQLite DO worked on Workers Free, while older Projektor docs described optional WebSocket as paid-only; the pinned artifact required verification. If R2 checkout was required, the proposed gate was to stop and evaluate an upstream-supported attachment-free deployment or narrowly scoped optional-R2 adaptation, rather than casually forking the application.

## Trial phases and evidence gates

These were proposed acceptance gates, not reported completed tests.

### P0. Preregister the minimum acceptance and competing hypotheses

Acceptance required: iPhone Safari/Home Screen PWA editing of a plan, wiki section, milestone/issue, and funding deadline with persistence after reload and a separate session; agent REST/MCP readback of phone changes and a permitted edit that preserves adjacent content; one archived conversation indexed once and referenced by two projects; denial of unauthorized app/API access including alternate hostnames; export and independent clean-storage restore; and no additional charge with usage within applicable free limits and operation unaffected by VPS outage.

Failure hypotheses included the client surface, Access/OAuth, Worker CPU, D1 schema/migration, KV/DO bindings, R2 subscription, app logic, stale client state, MCP permissions, and broken fixtures. A code defect was not to be presumed.

### P1. Baseline and lowest-cost local checks

Use upstream documentation and existing tests first; validate import/build or artifacts in isolation without production mutation. Define a working and deliberately invalid API case, expected outputs, and independent oracle before execution. Preserve release/commit, command, and raw output where possible; no broad generic suite was required before testing the core premise.

### P2. Isolated staging deployment — gated on free-tier preflight

The proposal called for unique names and separate D1, KV, OAuth KV, and R2 only if available within accepted account conditions; a pinned release; Cloudflare Access protection and checks against alternate-host bypass; and narrow OAuth metadata carve-outs only where needed. Protected data and token issuance were not to be exposed. Begin with one owner and synthetic projects, enable required functions only, and do not adopt releases automatically.

### P3. App, persistence and MCP parity

Planned paired browser/API checks covered valid create/update/reload versus unauthorized or wrong-workspace rejection; wiki edits preserving unrelated sections; issue status not implying Crosslink execution; UI and MCP/REST returning the same persisted state on fresh reads; distinguishing authentication, route, and D1 migration failures; and confirming both client acknowledgement and fresh D1-backed read.

### P4. Mobile and knowledge model

Planned real-iPhone checks included touch editing, Home Screen launch, keyboard, legibility, back navigation, search, date editing, failure indicators, and reconnect/reload. Offline editing was not to be assumed. Six representative records were proposed: ASES kernel, ASES resource solver, HMS, funding application, shared infrastructure, and one cross-project conversation. The check would assess multi-project linking without duplicate copies or false canonical authority.

### P5. Data preservation and release rollback

The proposed staging procedure exported data separately, checked readability/hash, restored into clean D1, and compared selected IDs, issue state, and wiki revisions. It distinguished attempted capture, successful upload, hash check, and demonstrated recoverability. A harmless pinned-release rollback and database compatibility check were proposed; code rollback alone does not reverse D1 migrations. Substantial artifacts were to be retained outside native CI, since an Actions job URL alone was not a durable archive. An external off-site backup was preferred only if consistent with cost and credential constraints.

### P6. Decision and selective hardening

The proposal was to adopt unchanged only if P0 passed within $0 limits; for a small isolated defect, identify the cheapest boundary test, record hypothesis/intervention, and recheck the original iPhone workflow; reject or defer if the core architecture failed rather than rewrite merely to retain Projektor. Ontology review agents were not to run mechanically; targeted conceptual review was conditional on unresolved system-of-record or identity/authority distinctions.

## Trial evidence record

The proposed append-oriented record included claim ID, frozen baseline/falsifier, account/client/hostname, exact release/commit/environment, paired controls, instrument state, raw observation, execution status, evidence quality, archive state, interpretation, untested scope, decision, and next action. Actual Cloudflare metrics were to remain distinct from estimates or provider-billed settlement; secrets were excluded from artifacts.

## Minimum rollout / non-goals

The proposed trial was one pinned release, isolated private app, a few synthetic records, browser/MCP checks, export/restore, and measured free-tier use. It excluded replacing Crosslink, moving canonical ASES specifications into the wiki, importing the whole conversation corpus, migrating provider balances, building an ontology registry, enabling a full multi-agent fleet, or automating funding submissions.

Only after successful acceptance would the plan gradually import summaries and application tracking, then explore one-way Crosslink milestone mapping. Bidirectional sync or a custom fork required demonstrated benefit.

## References

Original proposal and external references retained:

- [Proposal bundle](https://github.com/rock-solid-sites/ASES/tree/proposal/testing-and-assurance-method-2026-11-01/docs/proposals/2026-11-02-testing-debugging-ontology)
- [Testing and assurance proposal](https://github.com/rock-solid-sites/ASES/blob/proposal/testing-and-assurance-method-2026-11-01/docs/proposals/2026-11-02-testing-debugging-ontology/testing-and-assurance-method.md)
- [Debugging and fault isolation proposal](https://github.com/rock-solid-sites/ASES/blob/proposal/testing-and-assurance-method-2026-11-01/docs/proposals/2026-11-02-testing-debugging-ontology/debugging-and-fault-isolation-method.md)
- [Upstream-change awareness addendum](https://github.com/rock-solid-sites/ASES/blob/main/docs/proposals/2026-11-02-testing-debugging-ontology/upstream-change-awareness-addendum-2026-11-02.md)
- [Projektor deployment instructions](https://tajd.github.io/projektor/guides/deploying/)
- [Projektor source](https://github.com/TAJD/projektor)
- [Cloudflare R2 subscription requirement](https://developers.cloudflare.com/r2/get-started/)
- [Cloudflare Workers Free limits](https://developers.cloudflare.com/workers/platform/limits/)
