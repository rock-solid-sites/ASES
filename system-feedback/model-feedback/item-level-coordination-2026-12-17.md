---
title: IF-009 — Item-level coordination in a real reconciliation workload
version: 2026-12-17.1
program: ASES
layer: Research
document_type: Research Finding
status: Draft
authority: Derived
canonical_repository: ases
last_updated: 2026-12-17
---

# IF-009 — Item-level coordination in a real reconciliation workload

Date: 2026-12-17. Perspective: GPT-6.2 ChatGPT acting as coordinator, builder and adjudicator. Systems: Falsework, general Console, Agent System, execution/receipt lifecycle, Resource Solver and Observer. Tags: cognitive, interaction, recovery, epistemic; positive and negative. Evidence: actual repository reconciliation, [public PR 163](https://github.com/rock-solid-sites/ASES/pull/163), [public PR 164](https://github.com/rock-solid-sites/ASES/pull/164), and their CI receipts; detailed source and review receipts retained in authorized custody. This record is sanitized firsthand feedback, not an adopted specification.

## Original feedback (model's own wording, excerpts)

> Yes. I find the current process effective, particularly compared with the earlier manual reconciliation. However, it is more effective at ensuring quality than at minimizing coordination effort.

> Independent reviewers are genuinely contributing.

> Working with reviewable intermediate artifacts makes my job easier.

> Concurrent drafting and review is a significant improvement.

> Deterministic verification complements model reasoning exceptionally well.

> Too much of my work still consists of manually implementing orchestration rather than exercising judgment.

> I would make the individual reviewable work item, rather than the worker session, the fundamental unit of progress.

> The coordinator should primarily see exceptions, disagreements, evidence and decisions requiring judgment. Everything else should advance mechanically.

> Subjectively, I prefer this way of working. I have greater confidence in the results, better continuity across interruptions, and less need to hold the entire project in my working context.

The coordinator specifically described repeated dispatch/validation scripts, polling, fallback selection, partial-result recovery and receipt construction as friction. It also flagged a possible tendency for reviewers to demand improvements beyond material adequacy; distinguish material defects, optional improvements and editorial disagreements. These are expressed preferences and interpretations, not human-like feelings or measured cognitive/token savings.

## Observed outcomes

- Initial group-level validation rejected six completed adjudication reports. Per-item recovery retained 33 of 45 structurally valid decisions; 12 needed targeted repair. Ten repaired rows passed automatically, two cited real source lines omitted from the supplied packet and were directly checked against pinned originals. Structural validity was not substantive acceptance.
- First publication batch: 13 historical documents, ten final READY after full-document review, three READY after six targeted corrections were independently confirmed. Incomplete worker responses and inaccurate line coordinates required recovery; no entire completed investigation was repeated.
- Second batch: 18 separate draft requests, four concurrent writers, independent reviewers consuming each committed draft as available. 18/18 drafts, 18/18 evidence-validated reviews, 12 READY and six HOLD with 11 findings. Bounded correction confirmation recovered two failed free-route requests; an inconsistent affirmative explanation was rechecked against the corrected passage by another family. All 11 findings resolved. Every final candidate hash was bound to the accepted review or correction. No paid reviewer overflow.
- Actual post-merge checks verified exactly 13 and 18 stable-path replacements respectively, no added/deleted paths in either batch, exact retained originals and passing inventory CI. The summaries preserve research decisions, constraints, limits and negative controls, not old execution authority.
- The coordinator still manually wrote scripts, checked route eligibility, polled jobs, repaired validators, chose alternatives, assembled ledgers and prepared publication. One tool restriction prevented a combined confirmation launch; approved free routes were used separately. This is an observed boundary, not a diagnosis or a reason to circumvent restrictions. Do not confuse successful transport, parse, structural validation, substantive review, custody or publication with one another.

The second batch felt smoother; no controlled time/token comparison was performed. The workloads differ in size and content. No conclusion about model-internal mechanisms or overall speedup follows.

## Interpretation and candidate design

Retain stable objective and item identities independent of worker/session/provider identity. Bind each attempt to immutable input, expected output, authority and exact candidate digest. Persist independently reviewable rows as soon as valid; use a successor attempt only for the unresolved item or explicitly scoped repair. A malformed sibling must not erase a valid item; a valid row never implies semantic approval. Unknown admission or effects require reconciliation before retry; a known failure permits a new eligible attempt only under existing grants.

Use separate states for execution, result validation, durable custody, independent review, correction and external acceptance. Distinguish material HOLD with verified evidence from optional suggestion, disagreement or insufficient evidence. Evidence IDs or exact quotes with source identity are preferable to brittle invented line coordinates; retain actual coordinates after verification. Contradictory explanations are not confirmations merely because a boolean is positive. Changes invalidate review only for affected candidate identity; targeted confirmation has a declared scope and preserves earlier full review of unchanged material.

Default coordinator projection: objective, item coverage, ready/active/held/unknown counts, last material change, precise exception and next useful action, compact result references. Expand attempts, provider and validation diagnostics on demand. No mandatory model turn or poll loop to advance a deterministically eligible item. Preserve human control of scope, external effects, spend and final acceptance.

## Candidate evaluation

Use the already completed 31-document reconciliation as a bounded reference workload, not a reason to repeat historical research or publish again. Replay sanitized/synthetic equivalent item packets and receipts through existing components. Freeze baseline and fixtures, compare the manual orchestration pattern with a composed path. Inject partial batch, invalid quote, stale digest, duplicate event, known provider failure, unknown admission, restart, rejected permission, exhausted free allowance and inconsistent confirmation. Require no duplicate external effect, no loss of valid siblings, correct per-item resume, no paid or unauthorized fallback, and no false acceptance. Check both healthy silent work and genuine attention-worthy exceptions. Measure coordinator tool calls, repeated input/output bytes, repeated inference, useful results, recovery time and false/missed escalation against the same workload; no unsupported efficiency claim or universal metric gate. Begin with deterministic fixtures; optional bounded real free-model review only on approved public/synthetic input and qualified routes.

## Disposition and ownership

Candidate for Falsework M5 assignment-to-result and M6 recovery; M4 draft/review coordination provides a smaller composed demonstration. No change to independent desktop, archive or standalone web-agent delivery gates. Reuse existing assignment, launch journal, review intake, result lifecycle, receipt/index and recovery boundaries. Resource Solver owns eligible routes, funding and family constraints; Observer owns deterministic observations/correlation/attention evidence, not semantic decisions, admission or scheduling. Console presents intent-level invocation and progressive disclosure; existing orchestration/assignment composition owns item advancement. Keep durable evidence at existing destinations; no parallel registry, new global scheduler or mandatory service. See [IF-001](console-launcher-usability-2026-12-17.md) and [IF-006](operation-boundary-continuity-2026-12-17.md). Owner routing and implementation evaluation remain separate Work Notes actions; not implemented or evaluated as an integrated system yet.
