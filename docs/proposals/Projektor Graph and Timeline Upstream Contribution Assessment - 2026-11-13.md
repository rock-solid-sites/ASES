---
title: Projektor Graph and Timeline Upstream Contribution Assessment
program: ASES
layer: Requirements
document_type: Design Document
status: Draft
authority: Derived
canonical_repository: ases
depends_on:
  - docs/methodology/Software Customization and Upstream Compatibility Method.md
related_documents:
  - docs/methodology/ASES Bounded Project Build Method.md
consumed_by:
  - Projektor integration planning
last_updated: 2026-11-13
---

# Projektor: Graph and Timeline as potential upstream features

## Local reconciliation: current ownership and portability (2026-11-26)

This draft assesses possible upstream contributions; it records neither a submission nor an accepted feature. The November 10 PJDEV-2 baseline showed read-only issue and wiki relationship traversal, including cross-project edges within one workspace, but not a general semantic graph. PJDEV-9/12/14/16/19 cover Graph, Canvas export, mocked browser coverage, and shell/navigation; prototypes and user feedback do not establish native source integration or authenticated mobile acceptance. PJDEV-20 defines Portfolio → Project → recursively nested Subproject → Issue without a synthetic hub or silent flat-record migration. PJDEV-21 separates sourced first-discussed, proposed, and work-start milestones from issue activity; PJDEV-18 covers actual planned dates. Saved views (PJDEV-5/15), external dependency references (PJDEV-25), and CLI/discovery (PJDEV-7/13) remain separate questions. Work Notes records are not human planning data or same-system issue links.

The later canonical customization method prefers supported interfaces, removable extensions, small broadly useful upstream contributions, and the latest stable release subject to upgrade acceptance. Local release overlays are not maintainable upstream deliverables; no app-shell copy, arbitrary schema, permanent fork, or native migration follows. PJDEV-26 tracks clean upgrade/restore. Deployment and upstream submission or acceptance were not independently verified. Early scoped maintainer discussion need not wait for a substantial feature; distinguish discussion from submitting tested code. This reconciliation does not reopen surveys or launch implementation. Local private policies and ASES task-scoped information practices remain independent of upstream governance.

## Decision (proposal, not a submission)

**Propose a small read-only work-relationship Graph upstream first. Discuss Timeline separately, with an upstream-native, evidence-backed scope.** Neither feature is a prerequisite for a clean Projektor installation. The aim is inclusion in ordinary releases, avoiding an upgrade-sensitive private patch.

## Checked upstream basis

As of 2026-11-13, the latest published release was [v0.11.1](https://github.com/TAJD/projektor/releases/tag/v0.11.1), dated November 11; main was newer at checked commit 84c45b9d27426e2ae7c6bd68ac8706d9fc5348ba. Released and unreleased features are distinct. Projektor's [design principles](https://github.com/TAJD/projektor/blob/main/apps/docs/src/content/docs/philosophy/design-principles.md) emphasize work planning, readiness and dependencies, evidence, and workflow visualization for humans on the web and agents over MCP, with fleet-safe coordination rather than agent execution.

Existing primitives include issue links, epics, projects, wiki links/backlinks, flow metrics, and Kanban. [PR #170](https://github.com/TAJD/projektor/pull/170), merged July 31, demonstrates a first-party wiki relationship model with MCP/REST parity; it does not prove a graphical canvas viewer exists. [CONTRIBUTING.md](https://github.com/TAJD/projektor/blob/main/CONTRIBUTING.md) asks contributors to discuss larger features before coding. Public issue searches found no matching open Graph/Timeline discussions, though internal wiki planning may not be public; no maintainer acceptance was obtained.

The local related-graph prototype reads authorized project, issue-link, and wiki relationships and can export Canvas. The local timeline combines tracked issues with optional historical milestone evidence from specially formatted project wiki records. Both are exploratory, not portable upstream deliverables.

## Candidate A — work relationship Graph

**Fit: high, subject to maintainer interest.** A read-only view could show existing issue dependencies, epic parent/child relations, project membership, and wiki backlinks, helping people and agents see blockers and related specifications. Begin with existing authorization-checked data; do not add a schema just for visualization.

A small first feature could open from an Issue or Epic and show directly connected work items with status, labels, and native deep links. Bound expansion and pagination; handle forbidden or missing nodes; offer keyboard access and a text listing. Prefer existing REST and MCP relationships before proposing a graph API. Exclude local workspace routing, DOM/navigation overlays, Portfolio terminology, branding, and wide Canvas export from the first proposal. Any upstream PR should use normal source and ordinary build/tests, not patch release bundles.

## Candidate B — project Timeline

**Fit: plausible for work events and roadmap; uncertain for the local historical-evidence view.** Projektor records lifecycle and flow information. The local timeline also records when a Project was first discussed, proposed, or begun, using manually curated sources in a special wiki format. Such dates cannot be inferred from project creation; that convention is specific to ASES unless upstream adopts it.

A small upstream-shaped proposal could show a per-project or per-Epic chronology of verifiable status changes, milestones, sprint events, and recorded issue activity where existing data supports them. Do not invent pre-tracker history, equate creation with inception, or add tables/wiki formats without demonstrating need. Roadmap, activity history, and historical evidence register are distinct possible scopes for maintainers to assess.

## Contribution route

Discuss Graph first in a small issue: show one focused Issue-centered example, the data services it uses, and the accessibility and workspace-scoping approach; ask about roadmap fit and component placement before developing a substantial PR.

Discuss Timeline separately after clarifying whether it concerns activity, milestones, dependencies, or long-term historical evidence. Show grounded events and mark unknown dates as unknown. Do not send an unsolicited large PR or schema migration. If declined, retain a local feature only if a supported extension avoids changing upstream release artifacts or creating a permanent fork; otherwise defer it. Reliable clean core workflows take priority over optional visualizations.

## Status

Assessment recorded only: no upstream issue or PR was created, no production changes were made, neither capability is approved upstream, and neither prototype is certified portable. Reassess after relevant upstream changes or maintainer feedback.
