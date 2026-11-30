---
title: Researcher Harness — Checkpoint and Recovery
version: 0.7.0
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
last_updated: 2026-11-30
---

# Checkpoint and recovery

Preserve research progress and external execution separately. Use the existing repository for accepted artifacts and evidence, Work Notes for the active resume position and operational handles, and Projektor for evolving questions/decisions. Do not create another ledger, universal startup packet or competing research authority. Follow the canonical destination-first method. A checkpoint is not execution permission.

## Research progress

At a material transition or before handoff, verify the actual durable destination, then record only what is needed to resume: current question and scope, exact accepted artifact revision/path (and blob identity where consequential), evidence/assurance limits, outstanding obligation or blocker, existing request/run handles and next action. Keep historical decisions distinct from current ones. Preserve the selected reviewed context or its exact approved private destination if necessary; do not publish private context or merely assert that a working-tree file is durable. Read the actual remote destination after publication, and read back the Work Notes update; if one write fails, record that specific missing checkpoint and do not claim a complete handoff.

Recovery begins from the existing owning Work Notes issue, not from a chat summary alone. Read the referenced Git revision and content, current governing sources, applicable related-work notices and any actual external execution status. Do not redo completed work solely because the chat context or local workspace is gone. Reconcile material changes before continuing. Private operational details stay with the authorized owner. This is a procedural research checkpoint convention using existing owners; automated general Git publication, revision-checked Work Notes section updates and arbitrary researcher-session restoration are not implemented by this adapter.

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
