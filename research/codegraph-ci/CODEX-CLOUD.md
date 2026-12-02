# Codex Cloud — direct SSH compute runbook

Status: qualified for real portable CodeGraph execution on an authorized task; automatic task provisioning, lifecycle guarantees, and usage accounting are not qualified. This is a compute adapter, not a model execution requirement or scheduler.

## Setup and reuse

Use a published Codex Cloud environment with SSH enabled. In Desktop, enable SSH under Settings > Codex Cloud > Environments > Edit and publish. Start a Cloud task with the required environment, use Set up SSH to obtain the generated connection command and trusted fingerprint. The operator need not run terminal commands. Store the connection details in a private controller profile on TierHive; never publish task IDs, host keys, or credentials in the repository. Authenticate the VPS Codex CLI using the authorized ChatGPT account.

Use VPS Control to execute `ssh -o 'ProxyCommand=codex tcp-tunnel --environment-id %n'` with the task's exact case-sensitive identifier and remote user from the generated command. Verify the presented host fingerprint out of band before acceptance; subsequent calls require strict checking against the private known_hosts file. Do not use automatic trust or forward the VPS SSH agent. The tested profile is recorded privately in WNASES-54. Its availability must be checked on each dispatch. Use a bounded controller job for long execution and retrieve terminal status and output.

Check CPU quota, memory limit, architecture, disk space, reachability and approved source/engine identities before starting. A prepared VM can retain the engine and graph archive; reuse them only when their exact identities and integrity match. Do not keep idle compute artificially active. OpenAI documents saved state recovery up to seven days from the last start of a turn or task resume, not guaranteed continuous runtime or SSH renewal. Reuse existing healthy state; if unavailable, normal task resume or fresh task setup is required. Cold provisioning latency has not been measured. [Cloud environment docs](https://learn.chatgpt.com/docs/environments/cloud-environments); [Cloud lifecycle FAQ](https://help.openai.com/en/articles/20001545-using-codex-cloud).

## Execution

- Use a separate isolated workspace; check out the exact approved public ASES worker revision, not whatever commit happens to be present in the Cloud task. Verify the release manifest and install the standalone binary via `.github/scripts/install-codegraph-release.sh` if necessary. Use the approved digest-only mode only when signer attestation has already been verified by the release authority.
- Use the [common worker contract](README.md), `.github/scripts/codegraph-public-explore.sh`, and the [typed request contract](../../skills/current/codegraph-repository-research/SKILL.md). Pass the exact public source SHA and request as data. For the real qualification workload use `.github/scripts/qualify-codegraph-peritus.sh`. The worker requires Git, Bash, Python, jq, curl, tar and sha256sum; the tested image did not require npm or GNU time. Use Bash `time` if GNU time is absent.
- Set `CODEGRAPH_BIN` to the approved binary, `CODEGRAPH_RESULT_DIR` to a new absolute output path, and `CODEGRAPH_PORTABLE_MODE=export` with an unused absolute `CODEGRAPH_PORTABLE_ARCHIVE` path when building an absent graph. For restore set `CODEGRAPH_PORTABLE_MODE=restore`, the exact archive path and its independently trusted `CODEGRAPH_PORTABLE_SHA256`. Set `B2_CACHE_ENABLED=false` as required by the portable runner's interface. Never substitute a fresh build on restore failure.
- Use SSH to transfer the graph and complete operation receipts to the controller; stage the graph in bounded volatile storage, verify its SHA-256 and producer manifest, publish with the existing authorized e2 helper under a unique key, and verify authenticated readback. Storage credentials remain on the controller. Remove transient staging only after verified publication. Preserve raw result artifacts and durable provenance. Use verified archive identity on subsequent retrieval; never overwrite existing objects.

## Observed qualification — 2026-12-02

ASES worker `a7a5bccf70cd49018fe968020adb1c027d71da7f`; Peritus `9af00845b71a4ee793ecc2f9b5d05adb749a009d`; approved CodeGraph 1.6.7, extraction 30. Installer checked the approved digest; attestation was not repeated on this worker. VPS controller job IDs: fresh `23719c8cfa584eae`, restore `17d08c441c9d41da`, publication `d5f04c972e8e49c9`; all exit 0. See WNASES-54 for full storage receipt and private profile.

| Observation | Result |
|---|---|
| Guest visible | 3 logical CPUs, 9.7 GiB RAM, 60 GiB free disk |
| Effective quotas | 2 vCPU, 8 GiB RAM |
| Fresh index + export + 20 probes | 70.427 s (excludes install) |
| Restore + 20 probes | 16.047 s |
| Parity | 39 comparable stdout/stderr files byte-identical; status path output excluded |
| Index | 4,072 files, 73,900 nodes, 373,691 edges; complete; zero WAL bytes |
| Archive | 66,945,779 bytes; SHA-256 `0c438c7fa714d374404212903f8c9d574d5ca4713da25c464b4d9791ea831565` |
| Environment peak memory | 2,485,157,888 bytes; zero OOM events |
| Private durable e2 publication | PUT/HEAD/GET 200; exact length and SHA-256 matched |
| Later SSH check | 1.413 s; same hostname, engine and graph archive retained; guest uptime 1h58m |

The later check does not establish continuous availability, automatic wakeup, cold-start time or whether SSH extends the retention window. Independent other-provider restoration of this exact Cloud-produced artifact remains unqualified. Do not treat the observed VM as a permanent host.
