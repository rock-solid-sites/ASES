---
name: codegraph-repository-research
version: 2.1.0
status: current
description: Public repository structural code research using the portable CodeGraph executor, authenticated VPS-to-Codex Cloud SSH, verified graph archives and complete native operation receipts.
---

# CodeGraph repository research

## Operational route

Use the portable common executor through the VPS controller. For an available, authorized Codex Cloud instance, execute directly over its SSH transport; no model turn is needed to run the workload. Other qualified providers can execute the same worker when admitted under the provider-neutral resource policy. Resource Solver integration and automatic provisioning are not yet qualified. Do not invent an execution route or claim a launch succeeded without a receipt.

Use this skill for public Git source structure, definitions, callers, callees, implementations, execution flow and impact. For prose or exact source evidence use pinned Git reads. Private source, uncommitted work, arbitrary shell requests and source changes are outside this worker's scope.

## Controller procedure

1. Retrieve the [portable worker contract](../../../research/codegraph-ci/README.md) and the [Codex Cloud runbook](../../../research/codegraph-ci/CODEX-CLOUD.md). Resolve the public target to a full commit ID; record approved ASES worker commit and release manifest digest. Choose native operations and batch related questions.
2. Via VPS Control, connect to the authorized existing Cloud task using its private controller-side SSH profile and independently verified host fingerprint. Check reachability, effective cgroup limits, disk, source and engine identity. If unavailable, request normal task setup/resume or use another admitted portable provider. Do not assume a seven-day saved state window guarantees continuous uptime. No persistent keepalive is required.
3. Run the exact common worker `.github/scripts/codegraph-public-explore.sh` in the isolated remote workspace, with a separate unique result directory and the structured request passed as data. The canonical manifest specifies the approved engine; install the verified standalone bundle if missing. Use an exact already-attested approved digest on a credential-free worker; record whether live attestation ran.
4. Select a verified stored archive by exact repository/commit/engine/producer identity. Transfer it through the controller, verify the trusted expected SHA-256, and run explicit restore mode; never silently rebuild on restore failure. For a genuinely absent graph, select export mode and publish the verified graph to authorized private durable storage via the controller. Do not expose storage or controller credentials to the worker. Use the current storage inventory to select the exact object; do not guess its key or digest.
5. Verify the provider's terminal exit, each operation receipt, exact source and release provenance, complete index and archive integrity. Retrieve full stdout/stderr, `receipts.json`, `index-status.json`, `release.json` and `provenance.md`; previews do not establish completeness. Compare graph claims against decisive pinned source. An empty result is not proof of absence and native result limits can remain even with full output.
6. Preserve the result and provenance in the existing research destination. Reuse available verified state for related requests; publish durable archives independently of the task lifetime. Never delete storage objects without exact operator authorization.

## Structured request body

Use a literal first line `codegraph-v1`, then a JSON object with a single `requests` array of 1–20 operation objects. Do not surround the request body with Markdown fences. Total structured body is limited to 24,000 characters. Operations are executed against one immutable source revision and one index, avoiding repeated setup and cache transfers. This is a typed wrapper over upstream native CLI commands, not a shell interface.

Example body for the actual Peritus provider research (use the source revision in the source revision selector):

```text
codegraph-v1
{"requests":[{"op":"query","symbol":"ModelProvider","kind":"trait"},{"op":"implementations","symbol":"ModelProvider","depth":2},{"op":"node","file":"crates/model/peritus-provider-core/src/adapter.rs","offset":1,"limit":100},{"op":"files","filter":"crates/model","pattern":"**/*.rs"}]}
```

| Operation | Accepted parameters (in addition to `op`) |
|---|---|
| explore | `question` (required), `max_files` 1–40 |
| query | `symbol` (required), `kind` (supported indexed node kind), `limit` 1–500, default 100 |
| node | `symbol` and/or exact tracked `file`; file-only mode permits `offset` (1-based), `limit` 1–1000, `symbols_only` boolean |
| callers / callees | `symbol` (required), exact tracked `file` disambiguator, `limit` 1–500, default 100 |
| impact / implementations | `symbol` (required), exact tracked `file` disambiguator, `depth` 1–6 |
| context | `question` (required), `max_nodes` 1–100, `no_code` boolean |
| files | repository-relative `filter` directory, glob `pattern`, `tests` boolean, `max_depth` 1–20 |
| affected | `paths` array of 1–30 existing tracked source paths, `depth` 1–10, test glob `filter`, `cross_tier` boolean |
| cycles | no additional parameters; valid JSON with detected cycles and exit 1 is success |
| status | no additional parameters; index and coverage diagnostics |

All operations except explore and node return JSON. File paths must be exact repository-relative non-symlink paths, never external paths or project overrides. Qualified symbols such as `ProductRunner::run` are supported. Unknown or duplicate keys, invalid types, flags outside the contract, arbitrary shell commands and path traversal are rejected. Caller/callee limit is upstream's native bound; do not invent an offset flag. Narrow by qualified symbol and file or increase a valid limit; file-mode node supports real line pagination. Do not assume an upstream result cap is transport truncation; the full artifact preserves stdout, not results the engine never emitted.

## Source revision selection

The common executor accepts the backward-compatible GitHub `owner/repository` shorthand or a public HTTPS repository URL on github.com, gitlab.com, codeberg.org, git.sr.ht or tangled.org; a nonempty structured request; and an optional exact 40- or 64-hex commit ID or explicit `refs/heads/...` / `refs/tags/...`. Tangled transport resolves approved DID-addressed knot redirects separately from the canonical repository identity. Prefer its stable public `https://tangled.org/did:plc:...` repository permalink or documented `https://knot1.tangled.sh/did:plc:...` clone URL, with the repository DID document independently binding the approved hosting knot. Named and DID identities are not assumed equivalent for cache reuse; the native knot and DID permalink share one canonical identity. Other hosts and redirects fail closed; use no credentials for the public Git transport. Existing GitHub cache keys are retained; other sources are forge-qualified. GitHub-only retention/deletion inference is not applied to non-GitHub graphs. Real public SHA-256 and additional self-hosted knots require separate verification. Default selection resolves the remote default branch; for reproducibility resolve and record the full commit. Reject moved, unavailable or malformed revisions without substituting another snapshot. Annotated tags resolve to commits. Public PRs use the public source repository and explicit source ref/commit, not an implicit merge ref.

## Release maintenance and integrity

Read `.github/codegraph-release.json` from the exact approved ASES checkout. No independent version pins. The existing release check detects upstream stable version and asset changes; an update is not approval. Verify tag, Linux x64 bundle digest, signer attestation and extraction identity, then qualify actual Peritus operations, archive export/restore and negative integrity controls before promoting. Use exact source/producer identities, safe archive paths, closed SQLite database and validated receipts. Do not overwrite a verified archive or reuse across incompatible producers.

## Qualification and limitations

The [portable CI evidence](../../../research/codegraph-ci/README.md) and [Cloud execution receipt](../../../research/codegraph-ci/CODEX-CLOUD.md) document real Peritus qualification. Direct SSH, fresh indexing, local archive restore and private e2 publication/readback passed. Independent e2-to-Cloud restore, automatic provisioning, usage accounting and long-term lifecycle remain to be qualified. A graph's structural coverage is not a proof of program semantics or exhaustive reachability.
