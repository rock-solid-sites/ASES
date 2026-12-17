# Crosslink Dormant Capability Audit — Track B: Native File & Tool Restriction

* Audit date: 2026-08-28
* Examined deployment: Crosslink `0.9.0-beta.1+37789b51-dirty`; source snapshot `v0.9.0-beta.1-60-g37789b51` with a dirty working tree marker.
* Scope: Audit of dormant Crosslink features and the subset of restricted kickoff behavior available without new Engine code. Findings describe the supplied snapshot; recommendations are not claims of later adoption.
* Authority cited by the original: reviewed agent tooling and permission enforcement document §§2.4–2.5, Hookability Matrix, deployed `.crosslink/hook-config.json`, embedded defaults, CLI output, and source reads.

## 0. Execution summary — what this audit is and is not

The audit rechecked the enumerated dormant features and asked whether a kickoff agent can be limited to explicit allowed files without new Engine code. It reports deployed behavior, source-level behavior, V2 hub interactions, activation disposition, and limitations. The deployed binary and source were treated as matching apart from the dirty-tree marker.

No live kickoff was run. Container availability or enforcement, stale-lock stealing, enforced signing, sentinel startup, and induced integrity failures were not runtime-tested. Several claims rely on cited earlier review material rather than a fresh re-read of the relevant wrapper or guard logs. See the relevant sections below for those qualifications.

## 1. Deployed vs source fidelity

### 1.1 Deployed binary

The deployed CLI reported version `0.9.0-beta.1+37789b51-dirty`. Its help exposed kickoff, workflow, integrity, knowledge, and lock commands. Kickoff options included container, verification, permission mode, agent type, and branch base; workflow exposed `diff` and `trail`; integrity exposed counters, hydration, locks, schema, layout, and sign-backfill; knowledge exposed page and search operations; locks exposed list, check, claim, release, and steal.

### 1.2 Source HEAD

Source inspected at `v0.9.0-beta.1-60-g37789b51` covered kickoff launch/prompt/configuration, lock checks, signing, workflow commands, and embedded config. The audit reports no code difference between the deployed binary marker and the source description beyond the dirty working-tree marker. Source line references were snapshot-specific.

### 1.3 ASES deployed config (effective)

Reported effective values included `tracking_mode: strict`, `comment_discipline: encouraged`, `kickoff_verification: local`, `signing_enforcement: audit`, `auto_steal_stale_locks: false`, and `sentinel.enabled: false`. `kickoff.allowed_tools` was empty/absent. The config included agent-type overrides and bash-prefix settings. Several source-supported keys were absent and therefore used defaults, including kickoff timeout backstop, sandbox command, watchdog settings, agent binary, template required fields, and sentinel interval/concurrency settings.

The audit treats absent keys as dormant configuration paths, not nonexistent features. It also distinguishes the repo-local `hook-config.json` from V2 hub state: the config was not hub-synced. Config-driven features shape interaction with the hub (V2-adjacent); workflow history, integrity, knowledge, and locks directly read or write hub-related state (V2-native).

### 1.4 V2 (hub-layout) interaction — one paragraph for all rows

The described durable store uses `crosslink/hub` for issues, comments, and lock state, and `crosslink/knowledge` for knowledge pages. The local issues database mirrors hub data. `hook-config.json` is repo-local. These distinctions matter when interpreting which audited controls govern policy versus hub state.

## 2. Per-feature decision table (the deliverable’s spine)

The dispositions below are recommendations for the examined snapshot, not evidence that any recommended activation or fix was carried out.

| Feature | Snapshot finding | Disposition in audit | Reason / limit |
|---|---|---|---|
| `kickoff.allowed_tools` empty | Explicit list absent; auto-detection adds tools for recognized stacks and scans root plus one-level manifests. | Leave dormant conditionally | Consider explicit entries if deeper manifests or MCP tools are needed. |
| Per-type `kickoff.allowed_tools` | No per-type key or agent-type input to the allowlist builder was found. | Leave dormant; Engine change required | Builder-wide/reviewer-narrow tool lists are not expressible. `allowed_bash_prefixes` is a distinct issue-bypass mechanism. |
| Local allowlist wrapper vs container | Local Claude wrapper reportedly drops `--allowedTools`; container launch passes it through. | Fix before relying on enforcement | The wrapper evidence was inherited from a reviewed document; no live disallowed-tool test was done. Container enforcement was source-read, not runtime-proven. |
| `kickoff_verification` | Deployed `local`; CI/thorough verification affects post-implementation checking, not file restriction. | Leave global setting; select per issue as needed | CI adds cost and is orthogonal to path restriction. `thorough` is a CLI/sentinel option, not a registry value for this key. |
| Permission mode / skip-permissions | CLI supports permission modes and a skip flag. | Do not activate bypass for restriction | Bypass modes weaken the restriction goal. No bypass launch was tested. |
| Agent type / overrides | `reviewer` and `auditor` may provide write denial on the ASES S2 guard surface; prior matrix logs reportedly showed reviewer/auditor write blocks and builder allowance. | Activate reviewer/auditor for suitable read-only work; fix before claiming builder path restriction | Evidence is S2-specific and inherited from the Hookability Matrix; no fresh kickoff validated it. Bash-prefix settings do not form a file-path denylist. |
| `--base` | Branches a worktree from a validated ref. | Use when needed | Helps phase-on-phase work; it is not a file restriction. |
| `--container` | Optional Docker/Podman launch; source shows worktree mounting and allowlist forwarding. | Fix prerequisites before relying on it for restriction | Runtime/image availability and denial behavior were not tested. |
| `tracking_mode` | Global strict with builder-context relaxed override reported. | Leave current split | Tracking controls issue/commit discipline, not file paths. The override context behavior was not runtime-tested. |
| `comment_discipline` | Deployed encouraged; required/relaxed are alternatives. | Leave encouraged; consider required for audit-heavy work | Required adds provenance friction; gate behavior was not tested. |
| `signing_enforcement` | Deployed audit; enforced is available but not hot-swappable. | Leave audit; fix prerequisites before enforced | Enforced signing requires configured keys and may reject unsigned hub entries; rejection was not tested. |
| `auto_steal_stale_locks` | Deployed false; numeric choices multiply stale timeout. | Leave false | Safer for exclusive claims; stale-lock timing and steal behavior were not exercised. |
| Sentinel | Disabled; config includes polling and escalation settings. | Leave disabled | Autonomous dispatch would add unsupervised write surface. Daemon behavior was not tested. |
| `workflow diff` | Live output reported customized tracking config/rules and missing hook files. | Use as drift check | Output was observed; effects of the reported rule drift on restriction were not assessed. |
| `workflow trail` | Live trail showed typed chronology for issue #505. | Use for audit history | Reads hub comment history; it does not prove path compliance by itself. |
| Integrity commands | Available; layout returned skipped because no legacy `issues` directory was present in the V2 layout. | Use hydration/counters as preflight recommendation | Those checks were not run against induced divergence; sign-backfill remains dormant. |
| Knowledge | 31 pages listed; search/sync reported functional. | Capture restriction patterns if adopted | No new pattern page was created in the audit. |
| Locks | 59 locks reported; issue #505 was held by the auditing agent. | Check before restricted work | Locks serialize by issue, not file path; overlapping issues can still claim the same paths. |

Additional absent config keys noted in source: `kickoff.timeout_backstop_secs` (computed default), `sandbox.command` (potential OS wrapper hook), `watchdog.*`, `agent.binary`, and `template_required_fields`. The audit recommends leaving most dormant; `sandbox.command` is a possible fix-then-activate path for OS-level restriction, but requires an external wrapper and was not tested.

## 3. Per-feature deep dives

### 3.1 `kickoff.allowed_tools` — three sub-features

#### 3.1a Empty allowlist

The source builds an allowlist from base tools, verification-specific tools, detected project conventions, and explicit configured entries. The audit judged auto-detection sufficient for the examined repository’s root/one-level manifests, while noting deeper manifests may be missed. No deep-manifest kickoff or config hot-swap was tested.

#### 3.1b Per-type split

No `kickoff.allowed_tools.by_type` registry entry was found, and the allowlist builder does not take agent type. The similarly named per-type bash-prefix mechanism governs issue-bypass behavior, not Claude’s tool allowlist. The schema was not patched.

#### 3.1c Wrapper drop vs container enforcement

The audit’s key finding was that local launch constructs `--allowedTools`, but the reviewed Claude wrapper reportedly consumes and drops that option; container launch passes it directly. The wrapper claim comes from the earlier reviewed document and was not re-read in this session. No live launch or disallowed-tool attempt established enforcement. Therefore the audit did not consider local mode reliably restricted by this flag; container mode remained source-supported but runtime-unverified.

### 3.2 `kickoff_verification`

The deployed value was `local`. The registry offered `local`, `ci`, and `none`; `thorough` was available through CLI/sentinel verification settings. Verification concerns post-change evidence and does not create a pre-change file boundary. No CI/thorough kickoff was run.

### 3.3 `--permission-mode` / `--dangerously-skip-permissions`

CLI and source support permission modes and a skip-permissions option. The audit treats bypass modes as incompatible with a restriction claim; it identifies `default`, `dontAsk`, or `plan` as more aligned choices. Wrapper mapping details came from the earlier reviewed document. No bypass behavior was tested.

### 3.4 `--agent-type` / `agent_overrides.by_type`

The launch can select an agent type and pass it to the agent environment. The audit identifies reviewer/auditor write denial as the strongest native option for read-only review on the ASES S2 guard setup, based on earlier Hookability Matrix logs. It explicitly limits that claim: S1 did not load the same guards, and no live reviewer kickoff revalidated the deny. Narrowing builder bash prefixes does not impose file-path restrictions.

### 3.5 `--base`

`--base` selects a validated ref for a new worktree and adds parent-branch context to the kickoff prompt. It was recommended for phase-on-phase branching, not as a file restriction. No such kickoff was run.

### 3.6 `--container`

The source describes Docker/Podman launch, mount setup, and allowlist forwarding. The deployed default was `none`. The audit proposed container use for tool enforcement and potential filesystem isolation, but did not check runtime availability, pull the image, or test whether a disallowed command was denied. `sandbox.command` was also unconfigured and untested.

### 3.7 `tracking_mode`

The audit reports global strict mode with a relaxed builder override. Tracking governs issue/commit provenance, not path access. No commit was attempted to test the guard or the subtle agent-context condition noted in the reviewed material.

### 3.8 `comment_discipline`

The deployed value was encouraged. Typed comments appear in workflow trails; required discipline was proposed only for audit-heavy work. No close operation was attempted under required discipline.

### 3.9 `signing_enforcement`

The deployed value was audit; enforced mode is non-hot-swappable and would require signing keys across active agents/drivers. The audit describes signing as hub provenance, not file restriction. No unsigned sync or key-rotation scenario was tested.

### 3.10 `auto_steal_stale_locks`

The deployed value was false. The source-described threshold is a multiplier times stale timeout; the audit cites a 30-minute V2 timeout and gives 90 minutes for multiplier 3. It recommends false for exclusive claims. No stale lock or steal was induced.

### 3.11 `sentinel` (`enabled:false`)

Sentinel was disabled, with label polling and escalation settings present in config. The audit recommends keeping it disabled until restrictions are demonstrated, because it dispatches agents autonomously. No daemon or label dispatch was run.

### 3.12 `workflow diff` / `workflow trail`

Live output showed a customized tracking configuration, a 69-line rules difference, and missing hook files; the trail showed typed chronology for #505. The audit recommends these for drift review and retrospective evidence. It did not assess whether the rules difference changed restriction semantics or validate a JSON output schema.

### 3.13 `integrity` (counters / hydration / locks / schema / layout / sign-backfill)

The command surface was present. `integrity layout` returned skipped due to the absent legacy issues directory, which the audit interpreted as expected for V2 hub layout. Hydration, counters, locks, and schema were not run against deliberately inconsistent state, so detection behavior was not demonstrated.

### 3.14 `knowledge`

The live list showed 31 pages, including orchestration and hookability references. The audit proposes storing repeatable restriction patterns in knowledge, but no page was added. Sync mechanics were described from source rather than tested end to end.

### 3.15 `locks`

The live lock listing reported 59 locks and #505 held by the auditing agent. Source describes issue-level mutual exclusion and stale detection. Locks can support one agent per issue, but do not prevent distinct issues from claiming the same path. No stale lock was stolen.

## 4. Restricted-kickoff-to-allowed-files — which subset is natively achievable?

### 4.1 The question restated precisely

For the examined Crosslink version and source snapshot, which parts of “kickoff agent may only read/write an explicit allowed-files set” can be achieved without new Engine code?

### 4.2 Answer

| Restriction | Audit finding | Boundary |
|---|---|---|
| Tool-type restriction | Possible through container launch, or after fixing the local wrapper. | Local wrapper reportedly drops `--allowedTools`; per-agent-type allowlists are not supported. Container denial was not runtime-tested. |
| Read-only restriction | Possible for reviewer/auditor on the ASES S2 guard surface, according to prior guard logs. | Not portable to S1; no fresh kickoff validation. |
| Worktree/branch isolation | Kickoff creates a feature branch/worktree; `--base` can select its parent. | Git isolation is not an OS sandbox; broad commands or path traversal may escape the intended file scope. |
| Exclusive serialization | Issue locks can serialize agents assigned to the same issue. | Locks are per issue, not per path; overlapping issues are not detected. |
| Mechanical per-file allowlist | Not available inside Crosslink in this snapshot. | No `kickoff.allowed_files`/path key was found. An OS sandbox via `sandbox.command` or container mount restrictions is an external enforcement layer and needs setup; it was not tested. |

The audit’s boundary: tool-type restriction, read-only dispatch on the specified S2 surface, worktree isolation, and issue-level serialization have native mechanisms with the stated caveats. Mechanical per-path enforcement inside Crosslink does not. An OS/container layer may provide a route without Engine changes, but that is not an already demonstrated capability.

### 4.3 Minimal “restricted” recipe (no Engine code) for future kickoffs

The original proposed a workflow: classify review work for reviewer mode; for implementation, use container plus a minimal tool allowlist; add an OS wrapper for stronger path restrictions; lock the issue; check workflow drift and hub integrity before launch; then inspect the trail and changed paths afterward. This was a proposal only. No such recipe was executed, and the audit notes there is no automatic path gate today.

## 5. Recommended activation sequence (what to do with this audit)

The audit proposed first using workflow diff/trail and integrity hydration/counters as checks; considering required typed comments or enforced signing only with prerequisites; fixing the local wrapper or requiring a container before relying on tool restrictions; and using reviewer/auditor dispatch for suitable read-only work. It recommended keeping sentinel disabled, stale-lock auto-steal false, and bypass permission modes unused for restriction. These are recommendations, not recorded adoption.

## 6. Cross-reference to inputs

The audit’s cited inputs were the reviewed agent tooling and permission enforcement document, Hookability Matrix, deployed `.crosslink/hook-config.json`, embedded config, CLI transcripts, and source snapshot. Reviewer/auditor enforcement and wrapper behavior rely in part on prior cited evidence; they were not independently revalidated in the audit session.

## 7. Evidence appendix — verification transcripts (abridged)

Reported live evidence included the version string, kickoff help flags, workflow diff output, config-list excerpts, and lock count. Source anchors included kickoff launch and allowlist code, config registry, lock checks, and signing paths. These observations establish command/config visibility but do not establish untested runtime enforcement.

## 8. Certification

This historical summary preserves the audit’s distinctions between live observations, source-based findings, inherited evidence, proposals, and untested behavior. No live kickoff, container enforcement attempt, stale-lock steal, enforced-signing sync, sentinel dispatch, or induced integrity failure was reported as tested. The activation sequence and restricted-kickoff recipe remain recommendations from the 2026-08-28 audit snapshot, not current operational authority.
