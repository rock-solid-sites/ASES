---
title: V2 Guard Rewrite Design — Beta TUI Inventory + crosslink-guard V2 (tool-allowlist, path-allowlist, kill-pause, gated git)
program: EDASES
layer: Implementation
document_type: Design
status: Draft
authority: Derived
canonical_repository: edases
issue: 504
branch: feature/v2-guard-rewrite
depends_on:
  - .opencode/plugins/crosslink-guard.ts (1597 lines, current)
  - .opencode/plugins/orchestrator-guard.ts (335 lines)
  - .opencode/plugins/rtk-guard.ts (415 lines)
  - .opencode/opencode.json
  - .crosslink/hook-config.json
  - docs/research/registry/Hookability-Matrix.md (Surface Re-Validation 2026-08-24)
  - docs/research/agent-tooling-and-permission-enforcement-reviewed.md §2.4
supersedes: []
related_documents:
  - docs/research/Workflow Topology Design and Reasoning Record.md
  - docs/research/registry/Failure-Matrix.md
  - .opencode/permissions.md
  - .crosslink/knowledge/agent-orchestration-playbook.md
  - research/execution-engine-ui/synthesis/execution-engine-ui-synthesis.md
created: 2026-08-28
authors: [muse-spark-1.2-contributor via opencode-go]
---

# V2 Guard Rewrite Design — Beta TUI Inventory + crosslink-guard V2

## 0. Reading Guide

This design addresses issue #504: inventory Beta TUI (S1) plugin loading and `tool.execute` payloads, then propose a V2 `crosslink-guard` for tool and path allowlists, kill-pause handling, and gated git. It is S2-first; orchestrator and RTK changes are sketches for a later pass. The proposal was not implemented or adopted in this document.

Claims use the project’s WHY / WHAT / HOW CERTAIN / WHAT-NOT-TESTED framing. Evidence labels distinguish observed or code-read behavior from inherited evidence, guesses, and untested proposals.

## 1. WHY — the reasoning behind this design

### 1.1 The enforcement premise this design serves

ASES separates Orchestrator, Builder, Reviewer, and Auditor by authority. The design premise is that a read-only role should be structurally unable to write, rather than merely instructed not to. Existing guard enforcement depends on the runtime surface, so inventorying what loads and what arguments hooks receive is a prerequisite to treating guards as enforcement.

### 1.2 WHY Beta TUI inventory comes first (Cheapest-Test-First)

Skipping the S1 inventory risks “S1-dormant enforcement”: an orchestrator could assume a guard is active when it is absent and dispatch a Builder task that mutates state. The proposed cheapest discriminating check was plugin-load logging plus payload capture. Implementation before establishing those facts was considered premature.

### 1.3 WHY the four V2 pillars are non-optional

The four proposed controls address different gaps found in V1:

- **Tool allowlist:** `allowed_bash_prefixes` is an allow-fast-path, not a denial boundary; non-matching commands can fall through. Without deny-by-default, read-only claims can exceed actual enforcement.
- **Path allowlist:** tool restrictions alone do not prevent writes to arbitrary paths, including guard configuration and plugin files, or bypasses through tools such as `npm run`, `cargo build`, `opencode --pure`, or `git -C`.
- **Kill-pause:** V1 returns open when the `crosslink` CLI is unavailable, and its ordering relies partly on priority configuration. The proposal makes the kill signal higher priority and fail-closed in specified cases.
- **Gated git:** V1 normalizes several global git flags and space-padded chains, but does not parse bare separators and other shell forms. The design widens normalization at the commit, merge, and push boundary; push remains operator-only, merge gated for orchestrator and blocked for reviewer/auditor.

### 1.4 Design posture

The design targets S2, where worktree plugins were reported active. S1 parity remains open. Gate order is treated as semantic: health, kill-pause, blocked git, gated git, comment discipline, allowlists, then fallback checks. Deferred work is labeled as a sketch rather than presented as completed.

## 2. WHAT — Beta TUI Plugin-Loading Inventory (S1 vs S2)

### 2.1 WHAT was observed (evidence)

**S1 loading claim — evidence-based, inherited, not re-proven in this pass:** the Hookability Matrix’s 2026-08-24 Surface Re-Validation (established empirically by #425) and the #504 operator handoff report that Beta TUI loads only global fallback plugins (`plugins/plugin.ts`, `plugins/interrupt.ts`), not worktree guards (`orchestrator-guard`, `crosslink-guard`, `rtk-guard`). The matrix classifies `tool.execute.before` guard enforcement as S2-only. The handoff explicitly said not to re-prove S1 loading.

**S2 loading claim — proven by reported runtime evidence:** worktree `.opencode/opencode.json` loaded all three guards. Runtime logs reportedly showed a Builder filesystem write allowed and an Auditor write blocked. In the current worktree, orchestrator logs showed initialization in the V2 worktree and advancing Builder events. A separate crosslink log was inherited from a prior fork session, so it was not treated as current-session evidence. Plugin dependency installation also emitted failures for fork-pinned `@opencode-ai/plugin@1.18.13-pp3g-fork` on some paths.

A preserved S1 diagnostic probe did not load: OpenCode logged `SchemaError(Expected object at ["default"])`. The probe therefore wrote no payload log. The source offers two hypotheses, not a resolved cause: the loader may expect an object-valued default export, or dependency-resolution failure may have surfaced as a schema error before invocation.

### 2.2 Plugin manifest facts (S2)

The manifest declared `orchestrator-guard.ts`, `crosslink-guard.ts`, and `rtk-guard.ts`; the runtime was Bun, and hook logs were best-effort. The configured agent map reportedly marked orchestrator primary and the other roles subagents, while Markdown modes contradicted this; the winning configuration was unverified. MCP filesystem was enabled with its root at the main repository rather than the worktree. The deployed crosslink version and source HEAD differed by one commit. These facts were drawn from the manifest and reviewed report, not independently revalidated here.

### 2.3 Export-shape note (why `v2-probe.ts` failed)

Existing guards export a typed async plugin function as default. The probe exported a semantically similar async function but the loader rejected its `default` shape. The two explanations above remained hypotheses; this pass did not re-test S1 loading.

### 2.4 Implications carried into V2

The proposal is S2-authoritative; claims of enforcement on both surfaces remain unsupported until parity work lands. The fork-pinned SDK dependency was identified as a build fragility because divergence can prevent guard loading.

## 3. WHAT — `tool.execute` Payload Inventory (filesystem + bash)

### 3.1 The hook surface we actually intercept

The three guards use `tool.execute.before`; hook metadata is in `input` and live tool arguments in `output.args`. V1 crosslink guard handled `write`, `edit`, and `bash`; orchestrator guard handled write/edit/apply-patch and MCP filesystem operations, plus gated `task` launches.

### 3.2 Filesystem payload shape (authoritative)

The documented shapes were supported by S2 handler code and runtime logs: native `write`/`edit` use `filePath` and content or edit fields; MCP filesystem write/edit use `path`; create/move use `path` plus destination/source. Crosslink guard exempted only `~/.muse/` writes and had no path allowlist. It did not separately check create-directory or move-file operations; orchestrator guard had added those after #425. No V1 path denial protected `.crosslink/` trust-root files.

### 3.3 Bash payload shape (authoritative)

Bash arrives as `output.args.command`. V1 strips leading `rtk` and several global git flags, and uses a quote-aware splitter, but command matching and allow checks split only on space-padded `&&`, `;`, and `|`. Bare separators, `||`, backgrounding, substitutions, backticks, and subshells are not parsed and can be misclassified. V1 also did not inspect the `workdir` argument for paths outside the project. These are stated coverage gaps, not tested exploit demonstrations.

### 3.4 Intended live capture (deferred, not re-proven here)

The S2 payload shapes were documented from handler code and logs. S1 payload parity was only a guess based on the Hookability Matrix’s description of filesystem access inside `tool.execute`; no successful live S1 capture occurred in this pass.

## 4. WHAT — Current Crosslink-Guard Behavior Audit (V1, 1597 lines)

### 4.1 Control flow, in priority order (§3 of file header)

The reported V1 order was: health; kill/pause; `~/.claude/` exemption; blocked git; gated git and model-gated bash; issue-close discipline; allowed-bash fast path; relaxed-mode fallback; no-crosslink fallback; active-issue check; then no-work-item handling. The design notes that reordering changes guarantees.

### 4.2 Tool-allowlist — the "allowlist that doesn't deny"

Code reading classified `allowed_bash_prefixes` as an early allow only: a miss fell through to later checks. With an active issue, the sentinel could allow before a final denial, so the list did not deny bash in either tracking mode. Actual S2 denials were reported to come from blocked git, gated bash, and native role permissions. The proposed V2 changes this to per-role deny-by-default.

### 4.3 Path-allowlist — absent

No V1 filesystem path check existed beyond the `~/.muse/` exemption. The source identified writes to `hook-config.json`, local config, agent config, OpenCode config, and plugins as reachable through allowed tools. It also noted MCP’s main-repo root and native `external_directory` permission behavior as additional exposure; under `--auto`, “ask” was reportedly auto-approved. These observations motivate, but do not validate, the proposed path gate.

### 4.4 Kill-pause — best-effort path

V1’s `checkControlFlags` reportedly passed through when the CLI result was unavailable (`if (!result) return`), so the kill switch depended on CLI availability. Health checks could also tolerate a missing hub cache in worktrees. This is code-read evidence, not a fault-injection result.

### 4.5 Gated git — hardened in parts

V1 normalized `rtk` prefixes and global flags such as `-C`, `--git-dir`, `--work-tree`, and `-c`; it split canonical space-padded chains. Bare and other shell forms remained uncovered. The `.active-issue` sentinel was trusted without comparison to session status. Comment-kind checks queried `issues.db`; the source noted age checking did not validate the database alongside each count.

## 5. WHAT — V2 crosslink-guard Design (authoritative section)

This section records a proposal only. No V2 enforcement was implemented or tested here.

### 5.1 Tool-allowlist — from allow-fast-path to deny-by-default

**Proposed behavior:** check blocked git, gated git, and gated bash first; then allow commands matching the resolved per-role set. Otherwise deny, except for an explicit Builder relaxed-mode carve-out with a distinct log label. The proposal preserves role-specific overlays and makes misses visible in logs.

#### 5.1.1 Principle of operation (V2)

Under the proposal, non-matching strict-mode bash would be denied even with an active issue. Relaxed Builder mode would remain an explicit exception; other roles would still be denied. Role-specific sets would resolve from global defaults and overlays, including Builder additions and restricted Reviewer/Auditor commands.

#### 5.1.2 Configuration

Reuse existing `hook-config.json`, local config, and `+key` overlay mechanisms. The proposed `tool_allowlist_mode` would default to `fast_path` during rollout, then switch to `deny_by_default` after role lists were audited. Per-type `allowed_bash_prefixes` replace the root list unless the overlay explicitly extends it.

#### 5.1.3 Filesystem tool allowlist (same table, different tool names)

The design proposed denying native write/edit/apply-patch to Orchestrator, Reviewer, and Auditor except for the memory exemption and narrow `.kickoff-status` allowance. Builder writes would require the path and active-issue gates. Crosslink guard would also inspect MCP filesystem write/edit/create/move operations for defense in depth.

#### 5.1.4 Why this shape

Deny-by-default was preferred over continued blocklist additions because the reviewed report described a broad set of command and trampoline bypass classes. The rationale was to close a class of unlisted commands rather than chase individual examples.

### 5.2 Path-allowlist — closing the file-system leg

The proposal adds a shared path predicate for filesystem tools and extracted bash paths, with canonicalization and role-specific scopes.

#### 5.2.1 Predicate

The proposed predicate resolves paths relative to project/workdir and uses real paths where available to address traversal and symlink bypasses. It would deny writes to trust roots including Crosslink configs, database, agent config, OpenCode config, plugins, and agent permission files. Reviewer/Auditor paths outside the project would be denied. Builder access would generally cover the project except trust roots; Reviewer/Auditor would have narrow `.kickoff-status` writes and read access for review tools. The active-issue file’s treatment was refined later in the proposal and remains a stated design compromise.

#### 5.2.2 Bash file-path extraction

Because bash is unstructured, the proposal extracts paths for selected commands such as `cat`, `find`, redirection, `cp`, `mv`, and `rm`, resolving against workdir or current directory. Unrecognized commands would rely on tool allowlisting. Full POSIX shell parsing was explicitly out of scope; the bash path gate was described as best-effort, with deny-by-default and native permissions providing the stronger boundary.

#### 5.2.3 Filesystem tool vs bash duality

The same predicate would cover native write/edit/apply-patch, MCP filesystem operations, and bash path arguments. The MCP root’s main-repository setting was classified as a misconfiguration that the gate should contain, not as a tested containment result.

#### 5.2.4 Overlapping existing path layer

Native `external_directory` permissions were treated as supplementary because `--auto` reportedly approves “ask”; the proposed path gate would run independently of that setting.

### 5.3 Kill-pause — making the operator kill switch authoritative

#### 5.3.1 Ordering (V2)

The proposed order places health first and kill-pause immediately after it, ahead of the memory exemption, git checks, and allowlists. This is intended to prevent later fast paths from swallowing an operator pause or kill.

#### 5.3.2 Fail semantics — fail-closed when operator intent is explicit

The proposal would block if the CLI is unavailable but `.crosslink/.pause` or `.crosslink/.kill` exists. If neither a sentinel nor CLI result is available, it would degrade to read-only by blocking writes and non-allowed bash while allowing reads. These semantics were not fault-injected.

#### 5.3.3 Signal surface

The proposed signals were the existing strict CLI flags, a non-strict CLI fallback, and on-disk pause/kill sentinels. Existing kill/pause messages would be retained, with the reprioritization hint surfaced only after resume. These were design choices, not deployed behavior.

### 5.4 Gated git — hardening the normalization and the sentinel fast path

#### 5.4.1 What V2 keeps

The proposal retains global-flag stripping, `rtk` normalization, per-role gates, the active-issue fast path, and plan/result comment discipline. Orchestrator would gate commit and merge; Reviewer/Auditor would block commit.

#### 5.4.2 What V2 hardens

The proposal widens chain splitting to include `&&`, `||`, `;`, `|`, `&`, and parentheses, with quote-aware handling, and adds further git flag forms. It explicitly leaves commit-hook bypasses such as `--no-verify` and editor environment overrides out of scope, relying on post-commit auditing. Comment discipline remains “encouraged” by default; making it required is a separate rollout decision.

#### 5.4.3 Sentinel trust — validating the fast path

The proposal would compare the sentinel issue ID with session status on first gated use, memoizing validation for 60 seconds. A mismatch would be logged and require a session-work update before a subsequent gated operation; the current operation would still pass. Direct writes to `.active-issue` were ultimately allowed for practicality, with validation intended to mitigate stale values. This does not amount to perfect mediation.

### 5.5 Tool-allowlist, path-allowlist, kill-pause, gated git — priority summary

The proposed priority summary retains health at 0, kill-pause at 1, memory exemption at 2, blocked git at 3, gated git/model gate at 4, tool and path allowlists at 6, then active-issue and strict no-issue fallbacks. It proposes tightening stale hub-cache handling, widening git parsing, validating the sentinel, and promoting allowlists from absent/fast-path behavior to enforcement. All entries in the V2-change column are proposals.

## 6. Orchestrator / RTK Implications — Sketch for the Next Pass

### 6.1 Orchestrator-guard

No S1 parity change was proposed until S1 plugin parity is established. For S2, orchestrator guard would remain the sole non-Builder write block. A future shared path check would replace the basename-only `.kickoff-status` exemption with a resolved-path check. This remained a sketch.

### 6.2 RTK-guard

The design preserves RTK’s fail-open rewrite behavior because it is an optimization, not an enforcement boundary. It notes that allowlists must include rewritten forms such as `rtk read` for Reviewer/Auditor if rewritten commands are evaluated after transformation. This was a proposed invariant, not a runtime test.

## 7. Rollout Plan (phased — keeps the commit series green)

The proposed rollout had four phases: P0 add path logic and separator improvements while retaining `fast_path`; P1 log would-be denials in dry-run; P2 enforce deny-by-default, trust-root path denial, and kill-pause behavior; P3 design S1 parity separately. Suggested checks included log observation, false-positive review, and a direct hook harness. The plan was not executed, and the proposed dry-run harness had not been built or run.

## 8. HOW CERTAIN — the basis and confidence for every major claim

The source’s confidence labels were:

- **A, S1 plugin loading:** evidence-based, inherited from the Hookability Matrix and #425, not re-proven.
- **B, S2 plugin loading:** proven by reported plugin-load and orchestrator runtime logs.
- **C, deployed file/version facts:** proven by direct reads and snapshot references.
- **D, S2 payload shape:** proven by code reading and prior probe serializer shape, not an API-change inference.
- **E, allowlist is not a denial surface:** proven by code reading of the early allow and later fallthrough.
- **F, path allowlist absent and config writable:** proven by code reading; reachability claims derive from that audit.
- **G, kill-pause fails open:** proven by code reading, not runtime fault injection.
- **H, git normalization covers canonical chains only:** proven by code reading and visible absence of other separators.
- **I, orchestrator filesystem block set and RTK fail-open invariant:** evidence-based from code structure; no runtime fault injection for RTK.
- **J, S1 payload matches S2:** guess based on matrix description; no live capture.

## 9. WHAT-NOT-TESTED — what was explicitly not tested (negative-space disclosure)

1. No live S1 Beta TUI probe or successful payload capture was run in this pass; prior probe attempts failed to load.
2. No V2 runtime enforcement harness was run because the design had not been implemented. The proposed dry-run check was not built or run.
3. Kill-pause sentinel fallback and read-only degradation were not fault-injected against actual CLI unavailability.
4. Bash path extraction was not tested against POSIX edge cases including loops, process substitution, environment expansion, nested subshells, or heredocs; the design calls it best-effort.
5. No cross-agent race test exercised unresolved role attribution or fallback behavior.
6. No V1-to-V2 log rehearsal verified new labels against multi-agent log consumers; existing logs were described as unrotated and inherited across sessions.
7. No S1/S2 parity design was selected. The alternatives—execute-sandbox interception, execute denial, or CLI/wrapper hardening—remained open for a separate review.

## Appendix A — Files Read and Evidence Anchors

Evidence was drawn from the three guard sources, OpenCode and hook configuration, the Hookability Matrix, the reviewed permission-enforcement report, sampled guard and OpenCode logs, and the preserved failed probe artifact. Temporary log paths and forensics worktrees are historical evidence references, not public dependencies.

## Appendix B — V2 `crosslink-guard.ts` Skeleton Diff (what changes, not the full patch)

The source included a skeleton diff illustrating proposed gate reordering, wider git splitting, deny-mode bash handling, and shared path checks. It is a design sketch only; it is not an implemented patch and should not be read as evidence of tested behavior.

## Appendix C — Attribution

The design reuses the project’s reasoning-certainty framing from AGENTS.md, the eight-review synthesis style from the reviewed report, and the S1/S2 surface tags and evidence language from the Hookability Matrix per #425. These are attributed project materials; no external material is newly asserted here.
