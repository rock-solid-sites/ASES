# Portable CodeGraph CI execution

Status: candidate integration contract and bounded qualification, not a replacement production scheduler.
Owner direction (2026-12-01): provider-neutral CI-first execution using verified free/included allowance; Resource Solver selects per job, with TierHive a bounded fallback. No fixed primary provider, no automatic paid overflow.

## Reuse and boundary

The existing ASES CodeGraph request grammar, native operations, source checkout, release manifest, validation and artifact receipts are common execution logic, not GitHub provider policy. The existing Actions/B2 entry point remains the qualified production route. Portable mode is an explicit executor-side input, not an additional research operation or a way for a public issue to select arbitrary paths/storage. WU-10 and WU-11 establish bounded VPS/e2 canary operation; WU-11's compatible-layout test is not a real CI-to-CI transfer. Do not schedule full Peritus fresh indexing on TierHive under current memory caps.

The minimal integration relation is already present in [ASES-20's source reconciliation](../../docs/research/Resource%20Solver%20Specification%20Reconciliation%202026-11-02.md), not a new allocator or universal gateway:

| Boundary | Existing owner / required evidence |
| --- | --- |
| Semantic operation and immutable input | Existing CodeGraph structured request + exact public repository/commit; approved worker revision and release manifest digest. |
| Resource requirements | Workload profile (fresh vs restore/query), platform, observed RSS/time/storage, runner compatibility, bounded runtime and expected archive size. Unknown measurements stay unknown. |
| Route and attempt admission | Resource Solver / independent admission: exact provider product, account/funding/meter/period, fresh observed allowance, available slot, provider capability, time limit, authorized one-use attempt. A historical account or advertised quota is not current authorization. |
| Provider adapter | Start authorized pinned work; return provider build/run/job IDs, actual submitted revision, accepted/pending/unknown status and correlation; poll, cancel exact owned job, reconcile uncertain launch before retry. Native IDs and platform semantics retained. |
| Common worker | Verify approved release, source, archive producer and content, execute typed operations, return raw stdout/stderr and structured receipts. Provider does not reinterpret operation meaning. |
| Graph and evidence custody | Existing durable authorized store; immutable object identity, trusted expected digest and source/producer provenance. Provider artifact upload/download is transport, not the durable store or funding authority. |
| Completion | Provider terminal evidence **and** task-specific success, validated artifact/hash and substantive source-grounded query results; unknown/failure stays distinct. Cancel requested is not cancellation confirmed. Reconcile actual meter debits even on zero-price routes. |

Do not create a second job scheduler, generic resource ledger, synthetic provider allowance, or new canonical ontology in this slice. Adapter start/status/cancel are provider-specific lifecycle operations; storage publication/retrieval is separate from executor selection. One admitted job can use several meters; retain the existing Solver's exact account/product/route relationships. Independent release adoption and research correctness gates remain.

## Portable worker contract (Linux x64, public source)

Use the pinned ASES checkout, the approved engine installed by the existing installer, and the current request parser. The default installer still verifies signer attestation; a specifically authorized credential-free worker may verify the exact already-approved digest using the explicit approved-digest-only option. It does not attest on that worker; the approving authority must have already verified signer provenance. Never accept the digest-only route for an unapproved release. Neither provider credentials nor broad object-store keys enter public workers.

The common runner is .github/scripts/codegraph-public-explore.sh. New trusted executor environment:

- B2_CACHE_ENABLED=false. Portable and B2 modes are mutually exclusive.
- CODEGRAPH_PORTABLE_MODE=export or restore.
- CODEGRAPH_PORTABLE_ARCHIVE: absolute path in the controlled workspace. Export requires a nonexistent destination; restore requires a regular file.
- CODEGRAPH_PORTABLE_SHA256: mandatory trusted expected SHA-256 for restore, absent for export.
- CODEGRAPH_RESULT_DIR: unique output directory; keep complete operation receipts and results.
- CODEGRAPH_BIN: approved installed binary from the pinned manifest; this is executor-owned, not request input.

Export: after successful actual operations, checkpoint WAL, verify SQLite, produce standard .codegraph/** + .codegraph-b2-manifest.json with additive producer evidence (authority commit, manifest hash, release bundle hash, version/extraction/platform/CLI), publish atomically without overwrite, emit portable-archive-receipt.json. Restore: exact archive hash, safe member types/layout, source and producer identity, closed DB, DB hash, strict index compatibility and SQLite integrity before accepting query results. Restore mode does not fall back to building. Source authority manifest bytes must equal the worker checkout's approved manifest. Existing legacy B2 archives without producer fields remain readable through the existing B2 route; they are not silently accepted as producer-verified portable inputs. Future migration needs an explicit verified producer evidence policy; no cache-key change in this experiment.

No provider-specific archive format or version pin. Archive bytes may differ for independently built equivalent graphs; compare query results against the *same* transferred graph, not a demand for independent DB hash equality. The status operation includes runner-specific paths; normalize only those, retain other semantics.

## Qualification sequence

1. Common portable mode on existing qualified runner: actual Peritus 9af00845b71a4ee793ecc2f9b5d05adb749a009d, 20 operations, fresh/restore parity, wrong-digest/producer rejection and no overwrite. Existing security/cache/ref regression gates remain. Use only public fixed source/query qualification data.
2. AppVeyor manual-only hosted Ubuntu2404: exact pinned worker revision, actual Peritus fresh export and verified artifact. Reuse previous [pilot](../../docs/research/ci-portability-pilot/README.md), not a new production provider integration. See APPVEYOR-HANDOFF.md and appveyor.yml.txt. Qualification script is a thin wrapper around shared operations, not a copy of the indexing engine.
3. Independent Actions restore of the exact AppVeyor-produced archive in a disposable qualification workflow, after authenticated or public artifact retrieval with exact job ID and trusted hash. No B2 production mutation. Compare full 20 operation receipts, 19 non-status stdout and stderr, normalized status, source identity and DB manifest; record transfer, restore and peak RSS/time. No claim of cross-provider equivalence until actual artifact transfer and restore pass.
4. Later qualify the reverse direction and broker/durable e2 transport if material, without exposing broad credentials to hosted public workers. Add other CI candidates only against the same contract, provider-specific verified capacity and actual lifecycle tests. Current AppVeyor qualification does not prove live production start/status/cancel or automated Solver admission. Do not create a hardcoded preference or fallback sequence.

## Initial measured workload profile (same actual Peritus revision)

Initial candidate run 46619878385, artifact 15472671609: all 20 operations successful fresh and restored, 19 non-status outputs and all stderr byte-identical; one status output differs in runner-specific paths. Portable archive 66,943,551 bytes, SHA-256 46bb9a18e4da941fd1772ff0cbd5ba0433b714cc8775b2b51a8c747b364c69b6. ZIP digest independently verified. Fresh/export 44.45 s / 2,564,952 KiB maximum RSS; restore/query 13.57 s / 489,844 KiB maximum RSS. GNU time max RSS is not whole-cgroup peak; separate transfer/provisioning time, disk-backed vs tmpfs and aggregate RAM overhead must be measured before new admission profiles. Do not treat these as guaranteed minimum or as proof of full Peritus restore on TierHive. Detailed run links and final candidate disposition in the findings and WNASES-54.

Provider evidence: existing AppVeyor generic pilot observed 2 vCPU, 5.6 GiB RAM, Ubuntu2404, one hosted job and 3m01s build with most time checkout. No current account allowance is inferred. GitHub Actions/B2 qualified, AppVeyor generic workload only qualified until this pilot; Bitbucket/GitLab/other candidates need current allowance and executor qualification. The design is CI-first, not GitHub-first.

## Accepted common executor — 2026-12-01

[PR #155](https://github.com/rock-solid-sites/ASES/pull/155) merged at `696580767812dc4c9ada1f061b16fdf32be5f715`. Exact combined PR [run 46621348748](https://github.com/rock-solid-sites/ASES/actions/runs/46621348748) passed all qualification gates. Hardened core [run 46620704216](https://github.com/rock-solid-sites/ASES/actions/runs/46620704216) passed original release/B2/ref security gates, actual Peritus twenty-operation qualification, credential-free verification of the exact previously attested bundle, portable fresh and restore, wrong-digest and wrong-producer (recomputed archive digest) rejection without fallback, and no-overwrite rejection. Artifact 15472382949 was downloaded; ZIP SHA-256 `acdc96b53fe34734822550a4d4be69e297fc7f97f42775ea6612bd7a3df79a5f`, archive 66,948,864 bytes SHA-256 `093e0f5855bac4d732aa5c0035ffb4460e209f20cc31b1a7684142668be3aba8`, DB 334,471,168 bytes SHA-256 `718eac24a99b4e888b31d99706105c866759e0449e57161f7be1a871212e4d1c` independently verified. Four archive members only, no WAL. 4,072 files, 73,900 nodes, 373,691 edges; all 20 operation receipts OK, 19 non-status stdout and 20 stderr identical, status differs only projectPath/indexPath. Fresh export 57.76 s/2,575,772 KiB max RSS, restore 16.00 s/490,748 KiB. Separate runs are not a statistical benchmark, and cgroup memory/aggregate tmpfs peak is not measured.

AppVeyor wrapper and manual settings template are retained on main and syntax checked, not yet executed on AppVeyor. Dispatch gate is WNASES-54; use pinned accepted worker `696580767812dc4c9ada1f061b16fdf32be5f715` and [handoff](APPVEYOR-HANDOFF.md). No callable AppVeyor control in this Chat, no authenticated current allowance observation, no launch performed. Existing controller-side credential-enabled agent required. No live cross-provider transfer, solver integration, production B2 mutation or VPS work in this qualification. Existing production issue/manual route unchanged; the optional portable mode is executor-owned. The older B2 cache format without producer identity is not silently promoted into the portable producer-verified class.
