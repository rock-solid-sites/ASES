---
title: Researcher Harness — Machine-generated readiness receipts
version: 0.8.1
program: ASES
layer: Implementation
document_type: Guide
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - tools/researcher-harness/DECISION.md
  - tools/researcher-harness/RECOVERY.md
last_updated: 2026-11-30
---

# Machine-generated readiness receipts

Capture the actual checker outcome, not merely a model summary. In a trusted prepared checkout, with Node >=18 and actual Git, use:

```sh
node tools/researcher-harness/readiness.mjs capture . \
  tools/researcher-harness/trials/substrate-continuation-02/decision.json \
  ef6de8f4e150f29ab1ee758b127068bd0392c311 /tmp/rsrh-ready-unique.json
```

Optionally append both complete actual REST run/job JSON file paths. The wrapper validates approved packet/checker blob identities against the independently chosen preparation commit and captures the exact checker stdout, stderr, exit/signal/error, elapsed milliseconds, input digests, actual Git/Node executable identities and checkout/head/clean state. A failed checker produces a blocked receipt when capture prerequisites hold; a missing or changed prerequisite fails closed without claiming a receipt. It writes once, exclusively, outside the checkout, with restricted file mode. No installation or replay of instruments. A clean trusted workspace is required; do not use untrusted code with credentials.

The receipt is a local operational observation, not an attestation. The stage A reviewer inspects its bytes for sensitive content and retains the exact receipt and SHA-256 in the existing authorized private Work Notes or storage destination, with actual connector read/access observations, publication route and outstanding blockers separately recorded. Do not put raw paths, credentials or unreviewed logs on public main. Verify readback; a scratch file alone is not durable. Retain a pointer if using existing authorized storage, not a new service. Capture and retention are distinct operations; automatic Work Notes write is not implemented.

The stage B caller takes the independently retained receipt digest, verifies the receiving workspace and uses:

```sh
node tools/researcher-harness/readiness.mjs verify . \
  tools/researcher-harness/trials/substrate-continuation-02/decision.json \
  ef6de8f4e150f29ab1ee758b127068bd0392c311 /tmp/rsrh-ready-unique.json RECEIPT_SHA256
```

Reuse rechecks local identity and clean state without replaying the decision checker. Changed workspace, tools, source or receipt requires reconciliation and a fresh affected check. The receipt digest must come from the verified durable record, not a new hash of potentially changed local bytes. If an authorized operation changes the workspace during research, this initial readiness is not a perpetual gate. Local device/inode/path and executable hashes support change detection, not unforgeable host identity. Metadata digests and complete shape do not establish provider provenance or current connector access. Verify required connector access, model/allowance and authority separately. Never infer approval of physical/proof execution or publication from readiness. Do not alter the active pinned v0.8 trial; use this extension for subsequent receiving-session validation.
