---
title: Researcher Harness — Bounded Public Instrument Requests
version: 0.6.0
program: ASES
layer: Implementation
document_type: Guide
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - tools/researcher-harness/PROJECT.md
  - tools/researcher-harness/ENVIRONMENT.md
related_documents:
  - tools/researcher-harness/OPERATIONS.md
  - tools/researcher-harness/RECOVERY.md
  - tools/researcher-harness/VERIFICATION.md
last_updated: 2026-11-30
---

# Bounded public instrument requests

Use the existing GitHub connector and public standard-hosted Actions runner for deterministic, already authorized replay. This is a small researcher-side operation route, not a general scheduler, new MCP, proof worker or authority grant. Use existing verified evidence directly when replay would add no assurance. Never put a private question, file, credential, or unpublished candidate in a public issue.

## Available operations

| Operation ID | Exact existing input at 12d010eab53142550415a097fbe63cef17178ea4 | Expected |
| --- | --- | --- |
| lean-static | docs/research/kernel-0/substrate-reduction/proofs/StaticTransitionGraph.lean | Exact four named axiom outputs under Lean 4.19.0 |
| z3-induction | docs/research/kernel-0/abortable_induction.smt2 | 6 unsat then 2 sat under Z3 4.8.12 |
| cvc5-membership | docs/research/kernel-0/abortable_membership.smt2 | 6 unsat then 2 sat under cvc5 1.1.2 |

The catalog in [instrument.mjs](instrument.mjs) binds exact source revision, Git blob, SHA-256, qualified wrapper blob, tool version, timeout and expected stdout digest. It is an allowlist for these known cases only, not a general Lean statement comparator or SMT proof certificate validator. Node standard-library glue uses native Git, existing harness and native instruments; no third-party dependency, separate service or inference.

## Request, execute, collect

Generate the canonical JSON issue body with the actual catalog:

```sh
node tools/researcher-harness/instrument.mjs prepare lean-static z3-induction cvc5-membership
```

Select only the necessary IDs (one to three distinct operations). The existing authorized GitHub connector creates an issue in rock-solid-sites/ASES with the exact title `[rsrh-instrument-v1] public replay` and **only** the exact emitted single-line JSON body. No Markdown fence, additional instructions or arbitrary inputs. Verify the request issue number, ID, body and author by readback. Chat can assemble the same canonical payload via connector retrieval of the catalog, as in the qualified run. A researcher-visible executable does not automatically authenticate to the connector.

[Workflow](../../.github/workflows/researcher-instrument-request.yml) accepts only issue-opened events from repository owner ID 282379644, exact title and canonical body, first run attempt, public ASES repository. It validates before native tool installation, uses read-only contents permission, no secrets, exact tool versions and verified Lean archive checksum. It checks out the original source commit and checks each input blob and byte digest, current wrapper identity and actual workflow checkout. No issue text is interpolated into a shell command. The operation list selects fixed internal commands; arbitrary uploaded code, paths, versions, options or resource envelopes are not accepted. The maximum job wall time is 15 minutes, individual operations 60 or 120 seconds. This is a trusted public replay route, not hostile-input process confinement.

Use the connector's repository Actions runs endpoint with the expected head SHA (or recent runs if recovering); locate the exact workflow path, issue number in run title and owner/event identity. Preserve issue number, immutable issue ID, actual workflow head, run ID and attempt. Do not dispatch another request merely because result collection fails or status is unknown. The workflow does not automatically retry an issue; deliberate new requests require a new issue. Workflow concurrency/fencing and cancellation are not generalized here.

Read the actual job status and job logs. A successful run is necessary but not sufficient. The single `RSRH_RESULT` line contains the complete compact receipt: request body digest, issue ID and number, exact source/wrapper/workflow identities, run ID/attempt, each operation's input identity, version, stdout, stderr and native wrapper receipt, plus a SHA-256 of the serialized payload. Case diagnostics appear before final acceptance. No marker, ambiguous markers, failure, unknown, mismatched source/version/output or invalid receipt must not be reported as checked. Read the approved workflow and script at the run's actual head and compare with the independently selected expected revision; the receipt's own claimed revision is not authority.

The optional local verification command takes actual GitHub REST issue, run and job objects and the fetched log (or a retained exact log marker):

```sh
node tools/researcher-harness/instrument.mjs verify issue.json run.json job.json job.log
```

It checks request/receipt and individual log hashes, terminal run/job status, identities, selected operations and catalog expectations. Separately compare the approved workflow revision and code identities to the actual run; the command alone checks correspondence to run metadata, not an independent approved revision. Use only authenticated connector retrieval or otherwise trusted provider records. Hashes detect content mismatch, not an untrusted runner forging results. Logs are not permanent; retain material receipt evidence in its existing approved destination and close only the issue actually settled.

## Qualified scope

The live [request #141](https://github.com/rock-solid-sites/ASES/issues/141) ran all three operations on [run 46363158710](https://github.com/rock-solid-sites/ASES/actions/runs/46363158710), job 141662696328. Actual Chat connector dispatch and independent connector-result verification passed, including eight runner-side request controls and seven caller-side altered-result controls. See [verification](VERIFICATION.md) and [exact retained result marker](qualification/receipts/issue-141.txt). Independent caller checks in Chat used actual connector responses and a separate SHA-256 calculation. The standalone Node verifier subsequently passed actual provider-record and retained-receipt recovery tests through the [checkpoint recovery command](RECOVERY.md).

Qualification is restricted to known exact outputs; no arbitrary candidate proof submission, generalized admission/reservation/retry, independent UNSAT certification, automatic local connector access, or frontier Codex/session integration is claimed. The initial interrupted-collection recovery and durable receipt readback passed; next qualify caller-specific handoff. New research obligations must follow existing task/experiment authorization; do not enlarge the public catalog or launch a model as a fallback.
