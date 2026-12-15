---
title: Researcher Harness — Checkpoint and Recovery
version: 0.8.6
program: ASES
layer: Implementation
document_type: Guide
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - tools/researcher-harness/PROJECT.md
  - docs/methodology/ASES Task-Scoped Information and Handoff Method.md
related_documents:
  - tools/researcher-harness/INSTRUMENTS.md
  - tools/researcher-harness/REVIEW.md
  - tools/researcher-harness/OPERATIONS.md
  - tools/researcher-harness/VERIFICATION.md
last_updated: 2026-12-01
---

# Checkpoint and recovery

Preserve research progress and external execution separately. **The coordinator owns observation and research-position assessment; the controller owns custody and verified publication.** Passive observation is the default. Capture exact assignment/amendments, source pins, native session and turn identities and lifecycle, available emitted outputs and authorized artifacts, outstanding support requests, and the last substantiated claim with assumptions and remaining obligations. An emitted intermediate result can be incomplete or provisional; a provider terminal event does not establish scientific validity. Never assert that hidden reasoning or unpublished state has been recovered. Use a researcher-authored preservation request only when substantive communication is required or material loss risk warrants a natural-boundary exception. Do not interrupt research to obtain routine progress reports, require periodic summaries, or inject controller operational state into the worker context. Use the existing repository for accepted artifacts and evidence, Work Notes for the active resume position and operational handles, and Projektor for evolving questions/decisions. Do not create another ledger, universal startup packet or competing research authority. Follow the canonical destination-first method. A checkpoint is not execution permission.

## Research progress

At a material transition or before handoff, verify the actual durable destination, then record only what is needed to resume: current question and scope, exact accepted artifact revision/path (and blob identity where consequential), evidence/assurance limits, outstanding obligation or blocker, existing request/run handles and next action. Keep historical decisions distinct from current ones. Preserve the selected reviewed context or its exact approved private destination if necessary; do not publish private context or merely assert that a working-tree file is durable. Read the actual remote destination after publication, and read back the Work Notes update; if one write fails, record that specific missing checkpoint and do not claim a complete handoff.

Recover from the owning Work Notes issue. Read the referenced Git revision and content, current governing sources, applicable related-work notices and any actual external execution status. Reconcile material changes and use the verified work to resume the question. Keep private operational details with the authorized owner. Use the [Codex Cloud checkpoint operation](#save-and-continue-from-codex-cloud) to publish exact Git artifacts and restore the recorded research position.

## Instrument checkpoint

The public replay route has a compact machine-readable recovery view. It refers to the same existing GitHub issue/run/job and retained Git evidence, not a second execution record. See the actual [request 141 checkpoint](qualification/receipts/issue-141-checkpoint.json).

Before issue creation, retain the intended canonical request digest, selected approved workflow head and its script/workflow blob identities, intended destination and authorization in the existing resume record as needed. After creating the issue, retain the immutable issue ID and number with the exact body digest and verify the readback. Store the actual discovered run/job IDs when available. If the creation response is lost before an issue identity is established, reconcile through existing GitHub records and owner review: identical request bodies may represent distinct deliberate requests. An absent search result is not proof that submission did not occur. Do not automatically recreate the issue.

A checkpoint for an identified public request contains schema=1, repository, issueNumber, issueId, requestSHA256, approvedHead, workflowBlob, adapterBlob, runId, jobId and retained. Use null for undiscovered run/job handles and absent retained receipt; a retained receipt requires settled run and job IDs and a verified commit/path/blob plus receiptSHA256. The adapter's initial public-only scope uses the existing qualification receipt directory. No private request or proof belongs there. Select the approved head independently before accepting the run, never by trusting a receipt's self-declared revision. Verify the checkpoint's own Git/Work Notes destination and readback; preserve the trusted source of the checkpoint.

## Recover without redispatch

Use the existing connector to read the actual GitHub REST issue and the complete run listing scoped to the approved head, then the selected run's job listing and original job logs. The run listing must be complete and have unique native IDs; collect all pages or stop with incomplete coverage. A matching title is not sufficient: exact workflow path, event, owner, public repository, branch, approved head and first attempt must match. If multiple candidates exist, do not select arbitrarily. The known run ID and job ID, when present, must remain identical. Use the current provider status; a closed issue is not proof of successful execution.

On a trusted Git-capable workspace with the approved adapter and pinned commit objects already available:

```sh
node tools/researcher-harness/recovery.mjs \
  checkpoint.json issue.json runs.json jobs.json job.log "$REPO_ROOT"
```

Pass a literal dash for unavailable run listing, job listing or log. The command performs no network dispatch, writes no tracked files, creates no issue and does not launch instruments. It reads local Git objects and invokes the exact approved instrument verifier in a disposable temporary directory. Output is a recovery state and dispatch=false. For a successful terminal run/job and unavailable live log, it can recover an already retained exact Git marker, verifying commit/path/blob and the original receipt digest, then repeating the existing request/output/receipt checks. A supplied corrupted log is rejected rather than silently replaced with the retained receipt. No available trusted result yields awaiting-collection. A missing or unsettled run yields unknown or running-or-unsettled. Failed or canceled terminal execution is terminal-not-checked. These are observations, not leases, worker quiescence guarantees or authority to retry. A mismatch, incomplete listing or invalid checkpoint fails closed (exit 2).

If verification succeeds, use the same recovered result; no solver or model repetition. Keep the durable material receipt with its owner, verify the publication and update the existing resume position. The recovery command does not perform these mutations automatically. If provider metadata is unavailable, the retained marker alone is not enough for this command to verify current terminal provider state. This limitation is intentional.

## Qualified scope

The actual existing public request 141 was recovered using fresh provider issue/run/job records and live job logs in Actions, then again with deliberately omitted local handles and omitted live log, using the exact retained Git receipt. No new instrument request or solver execution. The standalone instrument verifier now ran as part of the recovery command. Nine state checks and nine rejection controls passed, with mutations on copies of real records for failure cases. See [qualification run](https://github.com/rock-solid-sites/ASES/actions/runs/46364424189) and [verification](VERIFICATION.md). The CI qualification specifically tests the live log as well as retained fallback and needs the live log to remain available for its complete suite; the recovery command itself supports absent logs. This is a bounded collection-interruption replay, not a live crash/fencing test or proof of exactly-once submission.

Next: actual frontier caller access and broader research checkpoint publication/recovery automation where warranted, followed by the existing controller's qualified delegation path. No new scheduler, storage service, model call, autonomous retries or cross-project authority is introduced.


## General research checkpoint — P3 candidate contract

Goal: one controller-owned verified preservation operation for meaningful available research evidence. The controller derives the request from observed output/artifacts and coordinator assessment by default. Return a concise result to the worker only if it changes the research task or answers a worker request; otherwise preserve the receipt externally. This is a serialized, recoverable operation across existing owners, not an atomic transaction. Do not introduce another persistent ledger or let the researcher audit account usage.

**Request:** owning Work Notes issue, approved repository and destination ref, exact intended commit/tree and changed-path inventory (path plus expected blob or deletion), expected previous ref, short resume position (claim/scope, remaining blocker or next obligation), and caller-resolved authority. Keep the worker's request small; the controller derives identities from actual Git state. A worker's reported hash is not verified evidence. Prepare an isolated continuation branch or approved main target; any draft PR fallback must be separately authorized and retained as provisional. A source pin or checkpoint cannot itself authorize publication.

**Sequence:** (1) validate request against approved scope, privacy and existing authority; establish one writer for this checkpoint and retain the exact intent in the existing work record before uncertain external writes. (2) Publish using the existing Git route with no force update. Where supported, use expected-head comparison plus non-forced fast-forward update; a stale head requires reconciliation, not a silent rebase or overwrite. (3) Independently read the actual destination ref and exact committed tree/blob identities; distinguish retained on the continuation ref from adopted on main. (4) Write the compact resume pointer to the existing owning Work Notes issue, with the verified commit identity and next obligation. Read back the returned comment identity/body or revision-aware update. (5) Return one verified checkpoint receipt or exact partial state, including current durable location and next recovery action.

**Recovery states (not an execution permit):**

| Observation | Next action |
| --- | --- |
| Intended commit reachable at authorized destination, expected content verified; Work Notes pointer verified | Complete; no mutation/replay |
| Git verified; no Work Notes write attempted | Record pointer once, then read back |
| Git verified; Work Notes write outcome unknown | Reconcile existing comment identity/body and owner; do not automatically create another comment on absent search result |
| Git write outcome unknown | Read actual ref, ancestry and contents; if committed, continue tracker stage without repeating publication; otherwise reconcile |
| Destination advanced/diverged, content mismatch, changed authority or conflicting owner | Block publication pending reconciliation; do not force update |
| Git or Work Notes unavailable | Retain exact known partial state and outstanding step; never report complete |

For a pointer append, use a compact deterministic identity based on the owning issue, destination and exact commit, and retain the returned comment ID. A repeated identity with different body or competing newer state is a conflict, not a new checkpoint. Existing Work Notes issue bodies have no exposed compare-and-swap token in the current connector; do not overwrite a shared body to simulate revision safety. A serialized append and exact readback is the first candidate route. A missing response or incomplete collection cannot prove that an append did not occur. Advisory issue leases are not proof of fencing against stale remote writes.

**Initial implementation boundary:** current GitHub connector exposes expected-head ref update, exact file/commit reads and draft PR creation; Work Notes exposes append and comment readback, but not a combined checkpoint operation. Reuse those operations through the existing authorized controller or connector composition; no credentials, new service, automatic dispatch or cross-store atomicity assumed. Native Codex shell Git authentication previously failed; do not make it a required path. Qualify the smallest complete operation on an isolated, approved checkpoint with positive readback and interrupted-write controls before offering it to the researcher. A mock or coordinator-only tool composition does not qualify the actual receiving session. Active WNRSRH-3 is unchanged. 


## P3 implemented slice — v0.8.3

[checkpoint.mjs](checkpoint.mjs) exports `checkpoint(request, approved, io, mode)` and a connector adapter. This is a trusted controller operation for an already-materialized commit, not a remote file uploader or permission service. The independently selected approved intent binds repository, branch, issue UUID, exact base/target/tree and sorted complete regular-file change inventory (before/after mode and blob, null for absence). The caller supplies a concise task-relevant resume string and resolves authority, sensitive content and serialization outside the function. Initial scope: existing ref, direct single-parent commit, exact final head, at most 64 regular-file changes, complete recursive Git trees and Work Notes comment collection. Divergence, unsupported types, incomplete reads and mismatches block. No automatic PR creation, rebase, force, merge, credential access, model launch or issue-body replacement.

The adapter calls the existing GitHub and Work Notes connectors, not a new service. In a trusted controller with these exact interfaces, use the reviewed pinned module (qualification revision `5c7419fcac43ff1b1d0f4e0b704922333212ad92`, code blob `9ecab4c6ac57cd197ad72f75eb2fe95b9f4ac9c9`). Node module import or a reviewed, exact-blob-pinned Code Mode load is sufficient; never execute arbitrary mutable remote code. The actual Chat tool composition was qualified using the latter. Example interface (caller constructs independently verified request/approval and configuration; no account identifier or secret in source):

```js
const io = connectorAdapter(tools, {
  repository: approved.repository,
  branch: approved.branch,
  issueId: approved.issueId,
  linkId: selectedAuthorizedConnection
});
const result = await checkpoint(request, approved, io, "start");
```

The adapter configuration must be resolved from the same authorized intent. Do not give execution credentials or caller settings to the worker. `start` is only for a known fresh attempt; after any uncertain outcome use `recover` (read-only). The function retains exact intent and receipt comments and independently reads the actual ref and immutable tree. If a successful write reply is lost, exact readback can settle it. If no matching intent/receipt can be read, absence alone does not authorize repeating the write. `resume-pointer` is a controller-only recovery action when it has affirmative evidence that no pointer write was attempted or explicitly reconciled the uncertain attempt. There is no automatic retry from an unknown Git or tracker write. A later head even if descended from the intended commit requires reconciliation; this slice does not decide whether a historical receipt is the latest position. A final head observation is not a lease or atomic proof of future state. Non-forced direct-child publication narrows stale-writer risk; connector expected-head behavior is not claimed to be a backend CAS. The caller must serialize; no enforcement across concurrent sessions or authenticated admission.

Run deterministic controls using `node tools/researcher-harness/checkpoint.test.mjs`. The exact test function passed in Code Mode and native Node 22.23.5 on Ubuntu 24.04 (21/21 each); [native CI replay](https://github.com/rock-solid-sites/ASES/actions/runs/46623235147/job/142558144889) verified the exact retained code and test blobs. Native replay used deterministic controls, not live connector writes. Live isolated publication with deliberately discarded successful ref and receipt responses and separate fresh read-only recovery passed on the revised build. See [verification](VERIFICATION.md#serialized-research-checkpoint-qualification--2026-11-30). Main retains code and tests; isolated qualification ref may be retired only after ordinary authority/custody checks.

### Save and continue from Codex Cloud

[The receiving adapter](checkpoint-console.mjs) invokes P3 in the researcher's existing Code Mode session, using native Git and the installed GitHub and Work Notes connectors. It sends one approved Git commit to a separate transfer ref. P3 verifies the immutable commit, exact parent and changed-file inventory before updating the checkpoint ref. P3 checks the ref and Work Notes records again before returning a verified receipt. The [live qualification](VERIFICATION.md#receiving-researcher-checkpoint-and-continue--2026-12-01) exercised two successive saves and an interrupted invocation.

The caller supplies `scope` with the authorized GitHub `repository`, existing checkpoint `branch`, distinct existing `transferBranch`, Work Notes `issueId` and exact allowed `paths`. It separately supplies `approval` with the exact expected `base` and approved `commit`, plus `runtime` with the authorized GitHub `linkId` and trusted local Git `worktree` for a save. Use one serialized writer. Start both refs at the approved base for the first save. The transfer ref is visible to the repository's readers as soon as Git transfers the approved commit, so its artifact and commit metadata must be suitable for that audience. Work Notes holds the research position.

For the qualified exceptional worker-initiated route, the researcher sends `{ commit, position }`. This route is not a requirement for normal passive controller custody. Use short `question`, `reasoning` and `next` text and include `rejected` when a relevant alternative would otherwise be reconsidered. Keep the parent objective, material scope or assumptions, and evidence references where they affect the next decision. The serialized position fits the existing 2,000-character Work Notes resume limit. The exact Git commit supplies the artifacts and ignores any uncommitted workspace changes. A new save takes the last verified checkpoint as its expected parent.

In Code Mode, load the two approved Git blobs from a trusted checkout. The qualification used the following pins. Select subsequent approved revisions independently of the request and its artifacts.

```js
async function loadPinned(blob, names) {
  const result = await tools.exec_command({
    workdir: trustedCodeCheckout,
    cmd: [
      "set -euo pipefail",
      `test "$(git --no-replace-objects cat-file blob ${blob} | git hash-object --stdin)" = ${blob}`,
      `git --no-replace-objects cat-file blob ${blob}`,
    ].join("\n"),
    max_output_tokens: 8000,
  });
  if (result.exit_code !== 0) throw Error("Approved checkpoint code unavailable");
  return Function(result.output.replace(/^export /gm, "") + "\nreturn {" + names + "}")();
}

const [p3, consoleCheckpoint] = await Promise.all([
  loadPinned("9ecab4c6ac57cd197ad72f75eb2fe95b9f4ac9c9", "checkpoint,connectorAdapter"),
  loadPinned("42104728d03abd4ca5d822b126818739c0d6c666", "researcherCheckpoint,codexCheckpointIO"),
]);
const io = consoleCheckpoint.codexCheckpointIO(tools, scope, p3.connectorAdapter, runtime);
text(await consoleCheckpoint.researcherCheckpoint({ scope, approval, request, mode }, io, p3.checkpoint));
```

| Caller-selected mode | Request | Result and next action |
| --- | --- | --- |
| `start` | Exact approved commit and position | Use for a known fresh save. Complete returns the commit, tree and Work Notes receipt ID. Continue the research assignment from the active question. |
| `recover` | Exact approved commit only | Use after interruption or uncertain outcome. Fresh Git and Work Notes reads recover the verified receipt and position or report the exact unresolved phase. A verified intent can supply the position while its pointer is unsettled. |
| `resume-pointer` | Exact approved commit only | Caller operation after affirmative evidence or explicit reconciliation that permits the outstanding append. It uses P3's existing pointer recovery. |

Recovering the recorded position requires the approved base and target, the owning Work Notes issue and live Git observations. The original request body and researcher worktree are unnecessary for this read. If transfer settled before any intent was retained, the last verified checkpoint remains the durable position. A partial receipt preserves available observations for reconciliation. Caller judgment governs any further mutation after an uncertain write. The caller also owns execution termination and its reason. Research completion follows the assignment's scientific criteria and authority.

This adapter is a bounded JavaScript integration with the existing P3 module and the Code Mode runtime. It reuses Git object transfer and P3's publication and recovery state. Its assurance relies on the caller-approved inputs, the trusted workspace and connectors, and serialization of writes. Qualification covered one receiving Codex Cloud assignment with both connectors and authenticated Git.
