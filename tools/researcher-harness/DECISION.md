---
title: Researcher Harness — Candidate-specific decision preparation
version: 0.8.4
program: ASES
layer: Implementation
document_type: Guide
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - tools/researcher-harness/PROJECT.md
  - tools/researcher-harness/CONSOLE.md
related_documents:
  - tools/researcher-harness/RECOVERY.md
  - tools/researcher-harness/INSTRUMENTS.md
last_updated: 2026-11-30
---

# Decision-specific preparation

Extend the existing reviewed context, not research authority. Coordinator supplies next decision and parent objective, applicable scope/trust boundaries, primary-source receipts with revision/page/table locations where relevant, counterexamples, alternatives, premises and open comparison. Apply the [research relevance procedure](OPERATIONS.md#research-relevance-and-abstraction-boundaries) when selecting questions, evidence and successor obligations; an unresolved detail below a settled trust boundary is a claim limit, not a research prerequisite. External facts are transcriptions, not a complete PDF or independent proof. Researcher retains selection and deduction. Readiness reviewer validates actual workspace and task-specific capabilities, not a universal install.

[Decision packet](trials/substrate-continuation-02/decision.json) carries the NAND leaf comparison at provisional draft PR143 revision 96214ba075c96c02e3e9158b49e069bb941ad884. Prior reviewed context is continuity only. This packet is a frozen historical trial; its concrete NAND comparison is not current authority to pursue electrical qualification. Follow the [current Kernel-0 scope](../../docs/research/kernel-0/substrate-reduction/README.md#current-scope-and-continuation) and the latest reviewed assignment before resuming. Reconcile its publication state before changing research files.

From the approved public ASES checkout with exact source commits present:

```sh
node tools/researcher-harness/decision.mjs check . tools/researcher-harness/trials/substrate-continuation-02/decision.json
```

Use trusted Git and Node >=18. Checks exact regular blobs and ranges, prior reviewed context, governing baseline, primary receipt structure and candidate fields. Reports actual Node path/version, Git version, PATH candidates and checkout; optional tools are listed but not invoked (including Go, to avoid the prior PATH collision). Obtain missing exact commits via authorized public Git fetch; no silent substitution. No source rebuild, tool installation or broad discovery. Check the approved packet and adapter blob identities independently at the receiving revision.

Optionally pass actual complete REST runs/jobs JSON as the final two arguments. Checks the known handles and collection completeness, not full execution receipt. Use [recovery](RECOVERY.md) for full verification. Missing metadata stays not checked; block a required action if it depends on it. Check the actual authorized GitHub and Work Notes read access and publication route. Report READY for source reasoning only when required checks pass; otherwise precise BLOCKED. If workspace changes, recheck affected identities.

Researcher receives same verified workspace, packet and readiness receipt. Use prepared sources, request genuinely new evidence where needed, prepare but do not execute unadmitted experiments. General candidate-proof submission remains unimplemented. A bounded [controller-side P3 checkpoint operation](RECOVERY.md#p3-implemented-slice--v083) is qualified in Chat for already-materialized single-parent commits; receiving-session integration, draft PR fallback and concurrency controls remain open. Use existing authorized publication and exact remote/tracker readback where the new route is unavailable. Record material evidence gaps, blockers and console friction; the caller records model selection, resource policy, actual telemetry and attribution separately. Use the worker/controller separation and scoped continuation in [operations](OPERATIONS.md). No launch implied.
