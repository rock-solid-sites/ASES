---
title: Researcher Harness — Baseline Verification Record
version: 0.1.0
program: ASES
layer: Research
document_type: Research Record
status: Experimental
authority: Derived
canonical_repository: ases
related_documents:
  - tools/researcher-harness/PROJECT.md
  - tools/researcher-harness/ENVIRONMENT.md
last_updated: 2026-11-30
---

# Initial verification — 2026-11-29

Scope: local wrapper behavior, not proof validity or unattended delegation. Temporary Chat Linux container with Bash, GNU coreutils 9.7, Git 2.47.3 and Node 22.16.0. No real Lean/Lake/elan/Z3/cvc5 executables on PATH; GitHub DNS resolution failed, so no download or real tool run. Actual TierHive and frontier sessions not accessed.

Tested exact files:
- harness.sh Git blob `74dbfa305309c517d0a1918612fe3b7ddd1872c7`; SHA-256 `941fb05d76242a03b4859d6d59e2c4dd54d3c78ab8214ab245875acaf1c60d4a`.
- test.sh Git blob `e9b51ccabdf1a7bcc79755f67ff91db2b01a0a28`; SHA-256 `c5762f9f509b3b038f3ea9db47e5d6b861d16c461078a95926f4052d7676b54e`.

```text
15 mock-wrapper assertions passed; no real theorem proved
lean    missing
lake    missing
elan    missing
z3      missing
cvc5    missing
git     present git version 2.47.3
timeout present timeout (GNU coreutils) 9.7
sha256sum present sha256sum (GNU coreutils) 9.7
```

Tests cover Bash syntax, mock inventory, input hash and process result, explicit not-qualified semantic status, no overwrite, nonzero exit, wrong Lean version refusal, timeout classification, unknown operation, invalid timeout and missing file. Expected rejection diagnostics were emitted. The fixture files are unexecuted examples with known expected outcomes. Remote readback matched tested Git blobs; no independent model review or runtime security claim. Real CLI integration, proof statement/axiom checking, independent sandbox and actual direct dispatch remain unqualified. No model call, external compute spend or deployment performed.

## Final mock-adapter extension

The extended test suite exercises both SMT adapters against argument-checking mock executables. It preserves an `unsat` result and an `unknown` result without classifying either as verified scientific evidence.

- Final test.sh blob `d1f1af124cbae0e8be647a98906061856062e44e`, SHA-256 `b0559e053164881410984fce0247b360c64a97674ec95987e044833ad080f42c`.
- Actual local output: `19 mock-wrapper assertions passed; no real theorem proved`.
- Final exact remote source: [2d2ab80b](https://github.com/rock-solid-sites/ASES/commit/2d2ab80b233dc6390e32ce5175bc395f4c0d8fd1); both the unchanged wrapper and extended tests match their locally tested blob identities.
- Live Lean, Z3 and cvc5 integration is still not tested. No additional resource expenditure or model execution.

## Local context console verification — 2026-11-30

Chat-only development, Go 1.23.2 and Git 2.47.3, trusted temporary local real Git repositories. Source/test blobs independently read back on public main: `727881c758f0c885fb27103b874e2095bb28fbc5` and `f43dd07c0685802043311bf02579410c3350cbbd` at [ab73a8d2](https://github.com/rock-solid-sites/ASES/commit/ab73a8d28761a059f6eedcd35595998bd2f18539). SHA-256 respectively `9ea816b25c74d4a852d9476c808b5b6f8d5dffab0fa9a353804b50f1258b9936` and `a41d3ad110edf8f448d04310493fd93346df5ae3bf2c695042b1998ae92d678f`. Initial test-only compile failed (implementation absent); final `GO111MODULE=off go test -v console.go console_test.go` passed all three suites, including 15 named negative subtests and three invalid decode inputs (0.271s package test time). `go vet` and build passed. Actual CLI positive/negative runs on a synthetic committed repository: exact pinned evidence returned, execution not authorized; mutable checkpoint produced blocked and exit 2. Working-tree modifications did not affect committed excerpt. No semantic retrieval, trusted policy selection, real proof/solver, remote authority, live tracker updates or worker execution tested.

[Clockless context fixture](fixtures/clockless-context.json) was assembled from independently retrieved real source lines at `12d010eab53142550415a097fbe63cef17178ea4`; evidence blobs f172290d8dbc94af15e0e4e60c70bcfc74f778fc (22–28), 20da5854554f7502b8094aa93246a7b0cecd3d9f (39–41), 4abc5b02cca65040d81cf12de4208b79b8927ac8 (19–23); skill index and two skill source files verified at `2c6e19f55a86feaa0a97d6c361a690102489c581`. Local GitHub DNS resolution failed (`git ls-remote`); real clone fixture execution not performed. No new model or paid route. [Console contract](CONSOLE.md) states limits and repeatable commands. The earlier 19 mock wrapper assertions remain a distinct baseline, not part of these tests.

## Index discovery connection — 2026-11-30

Scope: local Go console extension and thin compatibility bridge to the existing experimental Knowledge Index. Inspected actual upstream `indexer.py` blob `2047d41916f833fd6701eaec634287f9639b4585` and its documented query/schema/digest contract. GitHub DNS resolution still fails in the Chat container. No full ASES checkout, actual upstream module invocation or live research-index build was possible. The bridge test uses a local query-contract fixture (not the actual upstream module) and real SQLite FTS5 (3.46.1); its behavior and database-byte preservation passed. The Go tests use real temporary Git repositories; all five suites (including existing 15 named negative subtests) passed in 0.351s. Go 1.23.2 build and vet passed. New checks cover same-content excerpt selection, mutable revision rejection, digest mismatch, foreign/missing path, no matching bounded excerpt, universal-newline normalization and invalid export. In a local end-to-end smoke test, FTS5 query contract -> JSON export -> actual Go discovery CLI -> coordinator-selected evidence -> actual preflight CLI yielded matching excerpts and no execution authority; same export against a changed commit produced blocked status and no excerpt. The smoke used synthetic evidence and manually selected candidate, not a research retrieval quality benchmark.

Published exact locally tested blobs at [618bf6d5](https://github.com/rock-solid-sites/ASES/commit/618bf6d5d20f8b3b0b8735930c94836ce546d37b): console.go `317986a5cec5b8e6aff24a21a6d34e443bd20987`, discovery_test.go `6657e0b01f2e6361f3dd8187dc927b6914196fbb`, index_bridge.py `8e4e6930d25a19851deb3ba79a7a4e1faeccd78f`, test_index_bridge.py `a4015970e39dd387ac04e02d104d0a4372cca158`. Initial connector publication corrupted the regex via JavaScript replacement interpolation; readback caught it and [0ae4c3c5](https://github.com/rock-solid-sites/ASES/commit/0ae4c3c5abcf069d901c972a4cba03ac7521200b) restored the exact tested blob. Do not use the intermediate revision. Original one-file Go build/prepare invocation preserved. No third-party Go dependency, new index, service, model dispatch, funding or external experiment. Outstanding: run against the real pinned ASES checkout and upstream indexer; independently qualify evidence retrieval adequacy, semantic/relationship integration, actual Lean and controller capabilities. 

## Actual research and upstream integration replay — 2026-11-30

Operator corrected the previous assumption that inability to clone in Chat precludes real research testing. Native Git failed at name resolution (`git ls-remote https://github.com/rock-solid-sites/ASES.git HEAD`, exit 128, "Could not resolve host: github.com"). The local environment reports package-only network mode; the authorized GitHub connector and raw read-only skill retrieval work. No network policy, DNS, credential, or account changes were made. Use connector retrieval and byte-verified transfer to disposable local storage for bounded tests; do not interpret failed native Git as failed repository access. Direct native remote transport and automated whole-repository materialization are not qualified. No workaround attempts to bypass the network restriction.

### Input custody

Exact complete files fetched from the connector, transferred locally and verified with `git hash-object`:

| Source pin | File (relative to ASES root) | Git blob |
| --- | --- | --- |
| `12d010eab53142550415a097fbe63cef17178ea4` | docs/research/kernel-0/substrate-reduction/Combined-event-level-realization.md | f172290d8dbc94af15e0e4e60c70bcfc74f778fc |
| same | docs/research/kernel-0/substrate-reduction/Selective-reset-evidence.md | 20da5854554f7502b8094aa93246a7b0cecd3d9f |
| same | docs/research/kernel-0/substrate-reduction/Local-phase-discriminator.md | 4abc5b02cca65040d81cf12de4208b79b8927ac8 |
| `0b3edeca3089b9454018f40d7d9508a0d22f70e7` | scripts/knowledge_index/indexer.py | 2047d41916f833fd6701eaec634287f9639b4585 |
| same | scripts/knowledge_index/registry.py | 2500c0aa025b48edb72b27795233b487b49d4987 |
| same | scripts/knowledge_index/identities.json | b9037869f200c3cdb55f8e04fedfc4f380390726 |
| `2c6e19f55a86feaa0a97d6c361a690102489c581` | skills/current/README.md | 0779fcd874c57bc9aad0c0d8d4ee43735a10c538 |
| same | skills/current/workflow-orchestration/SKILL.md | da9e3973ab32dcc4fb92b3777e906505f4265fcd |

The prior locally tested v0.3 Go sources, bridge and tests still existed in the Chat scratch container and matched the published blobs above. A disposable partial Git repository combined these byte-identical sources at local commit `5fa29ca2bbf9116a739074147970e2c5b61ee901`. This is **not** the upstream commit, complete tree, or remote checkpoint. The original source pins above establish provenance. No duplicate research documents or scratch Git objects need retaining.

### Actual execution

Run the unmodified upstream indexer with the three exact Markdown paths as repeatable `--include`, `--require-registry` and `--default-visibility public`, writing a disposable SQLite database. Result: **3 nodes, 3 candidate observed metadata edges, 9 unresolved-reference diagnostics** (other dependency documents deliberately not included). Edges: Combined -> Selective; Local-phase -> Combined; Local-phase -> Selective, all depends_on, candidate/observed; no semantic validity promotion. The actual bridge imported the real indexer query function, exported the public hits, and the actual compiled Go console verified their digests against local Git.

| Literal query | Observed candidate |
| --- | --- |
| clockless publication | Local-phase-discriminator.md, 17–21 (prospective blocked scope, not the combined result) |
| wrong term | Selective-reset-evidence.md, 17–21 (introductory, not the actual counterexecution) |
| physical destination | Local-phase-discriminator.md, 17–21 (not the destination control) |
| global clock processor | Combined-event-level-realization.md, 20–24 (event result and physical qualification) |
| dual rail OR transition | Selective-reset-evidence.md, 39–43 (actual logical counterexample) |
| destination skew | Local-phase-discriminator.md, 31–35 (prospective physical controls) |
| actual destination | Local-phase-discriminator.md, 25–29 (observation setup) |

Each query returned one candidate, untruncated, with the expected published blob. Broad lexical input missed decisive passages; multiple targeted queries plus coordinator inspection were needed. This is a real limitation of the current all-term FTS search and earliest-best-line selection, not a general retrieval-quality benchmark. Do not auto-accept or silently equate a prospective test with measured evidence.

The preflight used the targeted finding/counterexample/control ranges above plus Local-phase 19–23 and 38–46 to preserve explicit lack of admission and physical-vs-model limits. Result: mechanically-checked, not-authorized-by-console, zero issues, five exact excerpts totaling 6721 UTF-8 bytes, real workflow-orchestration and index blob receipts. Every excerpt was compared against Git object bytes. This was an actual integration replay with a historical source/skill snapshot, not a live handoff, complete original fixture run at its upstream commit, or current skill-selection qualification.

Negative control: append a local marker to Combined and commit only in the disposable repo (`48508fdd52ce9a6805701f94ee665c844b13201e`); same actual index export at that revision returned blocked, "index content differs from selected commit; refresh or select correct revision", empty text. Returned to the clean replay commit. All five Go suites reran successfully (0.348s); bridge unittest passed (0.012s). No Lean/SMT, model worker, CI, new empirical research or remote dispatch. Full original checkout replay and larger-corpus/relationship-guided retrieval remain open.

**Practical procedure for subsequent Chat work:** inspect the actual intended environment before assuming clone access; retrieve selected exact public source pins via the existing GitHub connector, verify local bytes against returned blob identities, run native tools on the bounded subset, preserve source pins separately from local replay commit, and verify retained evidence through the connector. Use the existing read-only skill dispatcher for current governing sources; historical skill copies here are test data only. Prefer real research data for integration verification; synthetic fixtures remain useful for isolated negative controls, not a substitute for real integration. 

## Topic and relationship integration — 2026-11-30

Chat-only bounded implementation: read-only Go topic-navigation adapter and Python compatibility graph bridge. No new graph database, controller, service, credentials, execution authority or model dispatch. Native live Projektor search_wiki, get_wiki_page, get_backlinks and list_issue_links were used; authorized snapshots manually transferred to disposable local storage, with returned complete text lengths checked. No snapshot bodies or private topology published. This is a connector-assisted workflow, not automatic local authenticated transport or a transactional snapshot.

Actual local projection of two existing complete topic records:

- RSRH project topic: 3 resolved backlinks, 8 native issue links, 6 outgoing wiki pointers, 5 ASES source pointers (2 pinned files, 1 pinned directory, 2 moving refs), no truncation. Original substrate research directory surfaced without a lexical match. Page revision null retained; current status did not establish scientific validity. The observed page body was 3403 UTF-16 code units.
- Formal computation topic: 6 resolved backlinks, 2 native issue links, 6 outgoing wiki pointers, 3 ASES source pointers, 2 explicit related-work notice lines. The pending comparative-implementation reconciliation was surfaced unchanged, not disposed or executed. Page revision present; observed text length 4828. The counts describe the selected snapshots, not complete portfolio coverage.

Go 1.23.2: four local test suites passed (0.002s); go vet and build passed. Tests include incomplete snapshot, invalid identity, length mismatch, duplicate native link, missing issue ref, empty effective type, byte cap, mutable source marker, pinned directory, unsafe relative path, literal pending marker and fenced example. The bounded scanner is not a general Markdown parser, source authorizer or automatic related-work reconciler. Native link IDs and directions remain in private local snapshots.

Graph bridge: actual upstream graph_view.py (blob 9616448d2663cbfb7997cec4f3fb5b87d6ceca88) and existing index_bridge.py (8e4e6930d25a19851deb3ba79a7a4e1faeccd78f) copied via connector and Git blob identity checked locally. Two Python regression tests passed in 0.020s using real SQLite and these exact upstream projection functions. Tested direction/status preservation, a graph neighbor with no required lexical overlap, exclusion of private endpoint and private evidence reference, missing public seed, invalid hint, truncation and unchanged database bytes.

Real-data graph replay used exact source files at upstream 12d010eab53142550415a097fbe63cef17178ea4: Local-phase-discriminator.md (4abc5b02cca65040d81cf12de4208b79b8927ac8) and Selective-reset-evidence.md (20da5854554f7502b8094aa93246a7b0cecd3d9f), local Git blob hashes matched independently fetched originals. Reconstructed a disposable two-node SQLite subset of the metadata graph previously observed in the actual indexer replay above; used upstream native ID/digest and depends_on metadata semantics, not invented research data. The real Local-phase seed reached Selective-reset via candidate/observed dependency (meta:ffbd774120591ff3dd24d30a), with evidence ref to Local-phase. Actual graph CLI emitted one source hit, exact normalized content SHA-256 21486e6e0b4c2ba1e8493238312c8b9be3217df859708f087f8f8902441aaa2c, untruncated, with passage hint dual rail OR transition. This is actual graph projection/export with real research; not a fresh full upstream indexer rebuild, complete ASES checkout or a new scientific experiment. Prior Go excerpt/preflight verification used real indexer/lexical data; graph export through that Go CLI was not rerun in this turn. The existing IndexExport contract is unchanged.

Exact locally tested public source blobs: topic-navigation/main.go f9215b3953b754909f18d8af017667210a626265, topic-navigation/main_test.go 2203a8202b908a1e6832f5486a0eded6e0d8802c, graph_bridge.py 12330544f58d1f96a85c89a721a684e2b578d5e3, test_graph_bridge.py d9f78418020351eebfe930b72c0b54cc050c4635, all matched remote readback at [6775ac5e](https://github.com/rock-solid-sites/ASES/commit/6775ac5ee944cc30efcba405aacee15ee000057c). See [Topic and Relationship Navigation](TOPICS.md) for exact usage, boundaries and remaining qualification. No private snapshot persisted in public; actual graph implementation owners untouched. Next: explicit applicability/supersession review and passage selection on larger real-data context, qualify full graph-to-preflight flow and current intended workspace.

## Full topic-to-preflight real-source replay — 2026-11-30

Operator direction: use real research data and actual existing versions and execution routes by default wherever nondestructive. Synthetic cases are for deliberate isolated negative controls or genuinely unavailable real cases, not substitutes for integration verification. Preserve exact source identities, isolate temporary state and disclose any transfer/revision substitution. No scientific experiment, external worker, model dispatch, service or network-policy change was made.

**Source and execution custody.** Native Git remote access again failed DNS (exit 128); read-only web retrieval of the exact raw indexer URL also failed. The GitHub connector returned the actual files at public `da0c6766a9f8ecec7c4a4f26ddc23e2f38c79df3`. Transferred verified source to disposable local storage (not a complete clone). Checked Git blobs: console.go 317986a5cec5b8e6aff24a21a6d34e443bd20987; topic-navigation/main.go f9215b3953b754909f18d8af017667210a626265; graph_bridge.py 12330544f58d1f96a85c89a721a684e2b578d5e3; index_bridge.py 8e4e6930d25a19851deb3ba79a7a4e1faeccd78f; upstream indexer.py 2047d41916f833fd6701eaec634287f9639b4585; registry.py 2500c0aa025b48edb72b27795233b487b49d4987; identities.json b9037869f200c3cdb55f8e04fedfc4f380390726; graph_view.py 9616448d2663cbfb7997cec4f3fb5b87d6ceca88. Original fixture clockless-context.json 93d4532109bfaf0012c1beb80cf7eb0ef1144226. All three original substrate Markdown files at 12d010eab53142550415a097fbe63cef17178ea4 match the published blobs above. Actual historical skill snapshot at 2c6e19f55a86feaa0a97d6c361a690102489c581: index 0779fcd874c57bc9aad0c0d8d4ee43735a10c538, compact-prompt 506857f0a7dbd83a9a12e4db061a0379af778287, workflow-orchestration da9e3973ab32dcc4fb92b3777e906505f4265fcd. Manual transfer required correcting transcription differences in indexer and workflow skill; final hashes matched before use. No source implementation changes. Current governing coordination skill was independently read via its read-only canonical URL.

**Run path and outcomes.**

1. Refreshed both authorized Projektor topic pages, backlinks and issue relationships through existing connector. Selected native fields matched the previous real local snapshots by canonical UTF-16 length and FNV-1a 64-bit change-detection fingerprints (not a cryptographic equality proof). Ran the compiled actual topic-navigation program against those snapshots. The RSRH topic exposes a pinned substrate research directory at upstream 12d010ea; the formal-computation topic still exposes its pending reconciliation notice. No private snapshot or topology published, no automatic local connector transport claimed.
2. Selected the three public research files from that actual pinned directory. Constructed a disposable local Git commit `0b4278272d3b2c71c760ebee51d986518cca990f` containing byte-verified sources and the real tools/skills. It is a local replay commit, not either original upstream commit. Built actual index with native indexer CLI, repeatable --include for the three original files, --require-registry, --default-visibility public: 3 nodes, 3 candidate/observed depends_on edges, 9 unresolved references to omitted documents. No hand-built graph or mock query.
3. Real graph bridge with seed Local-phase-discriminator native source ID and hint 'dual rail OR transition' returned 3 nodes, 3 directed relationships, 2 source hits, untruncated. Passed its actual IndexExport to the compiled Go discovery CLI: Combined-event-level-realization lines 31–35 and Selective-reset-evidence lines 39–43, both candidate and blob-verified. Actual lexical bridge query 'global clock processor' returned Combined lines 20–24, blob-verified. The graph supplies the counterexample source without requiring full query overlap; the better event-level excerpt came from lexical discovery. Source selection is still manual and scientific applicability not mechanically established.
4. Actual original fixture, with only commit references translated to the local byte-equivalent replay and an explicit local-replay assumption, returned mechanically-checked / not-authorized-by-console, 3 excerpts, 5252 UTF-8 bytes, both actual skill receipts, zero issues. Full graph-to-preflight run based on the returned candidates and coordinator-selected limits: Combined 20–24 (finding), Selective 39–43 (counterexample), Local-phase 19–23 and 31–35 (prospective limits/controls). Actual preflight: mechanically-checked / not-authorized-by-console, 4 excerpts, 4762 UTF-8 bytes, both skill receipts, zero issues. Verified every output excerpt and blob against native Git object reads. No acceptance of physical realization or permission to execute.
5. Negative controls: original unmodified upstream-ref fixture correctly blocked (exit 2) because the original Git commits are not present locally; never misrepresent local replay as original checkout. On disposable changed-source commit e420a982df71ba1049d420752041c5dfa05234ac, same graph export rejected changed Selective source with empty text and explicit content mismatch while unchanged Combined remained a candidate. Returned to clean local replay. Actual public SQLite database SHA-256 unchanged throughout discovery and preflight. Go topic-navigation four suites passed (0.003s); actual graph bridge two tests passed (0.017s).

**Disposition.** Full selected real topic -> source selection -> actual upstream index build -> native relationship export -> actual Git discovery -> coordinator-selected evidence -> preflight execution path passed. This closes the earlier missing graph-to-preflight verification and reconstructed-graph limitation. Original full upstream checkout/commit-object replay, automated connector-to-local transfer, larger corpus coverage, semantic passage adequacy, explicit applicability/supersession validation, live mathematical tools and controller integration remain open. No claim of measured research productivity or production enforcement. Treat real paths and actual versions as the default for further nondestructive work.

## Native Git transport diagnosis and exact-object recovery — 2026-11-30

Native Git 2.47.3 in the Chat execution container: getent ahostsv4 returned no addresses for github.com, api.github.com, raw.githubusercontent.com and codeload.github.com; git ls-remote public ASES HEAD returned exit 128, "Could not resolve host: github.com". No evidence of repository corruption, failed GitHub account authorization or GitHub outage. The existing GitHub connector GET route successfully retrieved original Git commit metadata, root and nested trees (docs/research/kernel-0/substrate-reduction), and exact file content. Current read-only skills retrieval also worked. Do not attempt to change platform network policy.

Actual proof of native original-commit reads: fetched GET /repos/rock-solid-sites/ASES/git/commits/12d010eab53142550415a097fbe63cef17178ea4 and GET /git/trees/dbd0bf24c3143cc6889dba8a6d420cb4bfc6dff6. Reconstructed the unsigned commit from returned author/committer identities and epoch, matching original +0100 offsets and trailing newline by exact SHA-1 object hash. Reconstructed the complete 44-entry root tree from returned names, modes and object IDs in canonical Git tree order; exact tree hash matched. Fetched .gitignore at the original commit and verified blob e5a29603fde025e8ca09d6ef05994f661bd8add7. In a disposable bare local repository, git hash-object -t commit/tree -w yielded exactly the original commit and tree IDs; git cat-file -t returned commit; git ls-tree ORIGINAL -- .gitignore returned the expected mode/blob; git show ORIGINAL:.gitignore compared byte-identical to the original source. No replacement commit, remote write, new service, proxy, network-policy change or additional inference worker. The local object database is incomplete (selected objects only), not a clone or fsck-clean repository. The nested tree chain was successfully retrieved via API but not all trees materialized locally, and the full original fixture was not rerun in this turn. Signed commits and unusual headers require different reconstruction/verification; never accept nonmatching objects. Connector responses are not direct binary pack or archive transfer.

Disposition: ordinary Chat file/source retrieval and publication are available via existing GitHub connector; for scoped native revision checks, exact original object reconstruction is viable and demonstrated. Manual data transfer is inefficient and not yet automated. For complete checkout/history and whole-repository native execution prefer existing authorized Git-capable compute (e.g. GitHub Actions or development host), subject to actual availability and quota; not freshly executed in this diagnosis. Do not treat native DNS failure as a reason to substitute synthetic research or declare all GitHub access blocked.
