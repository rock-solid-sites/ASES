# Design: `rtk-guard.ts` — OpenCode Native RTK Transparent Rewriting

**Status:** Proposed  
**Layer:** Execution (OpenCode plugin)  
**Location:** `.opencode/plugins/rtk-guard.ts`  
**Depends on:** `@opencode-ai/plugin` and `rtk` on `PATH`  
**Companion analysis:** `docs/research/harness-evaluations/2026-07-12-rtk-opencode-gap-analysis.md`  
**Pattern source:** `.opencode/plugins/crosslink-guard.ts` (read, not copied)

## 1. Overview

The proposal is an OpenCode plugin to restore RTK transparent rewriting. RTK (`rtk-ai/rtk`) caches or compresses common command output to reduce LLM token use. Claude Code uses a `PreToolUse` hook, but OpenCode does not run Claude Code hooks (FIN-01, validated). The source reports that only 0.6% of 779 tracked commands used hook rewriting (FIN-03); explicit prefixes or pass-through accounted for the rest.

The proposed plugin would register `tool.execute.before`, inspect bash calls, and mutate `output.args.command` to prefix optimizable segments with `rtk`. It is designed to be transparent and fail-open: never block a legitimate bash call, and pass commands through unchanged on errors. Unlike the read-and-block `crosslink-guard.ts` pattern, this design mutates the command and therefore requires a structural loop guard.

## 2. Hook Registration & Lifetime

The design says OpenCode auto-discovers `.opencode/plugins/*.ts` (OBS-09), so no `opencode.json` change is proposed. A default `Plugin` factory would register `tool.execute.before`, branch on case-insensitive `tool === "bash"`, and rewrite the mutable `output.args.command` field. The source labels output-argument mutability OBS-06/07, but warns that runtime mutation for bash is not validated: FIN-02 is “Supported,” not “Validated.” A harmless-marker smoke test is a prerequisite to implementation beyond the skeleton.

The factory is expected to run once per session. State such as the resolved RTK path or static command list would be initialized lazily. Because parallel bash calls may invoke the hook concurrently, the proposal calls for reentrant behavior and no shared mutable counters or single-thread assumptions.

## 3. Command Classification Strategy

### 3.1 Latency gate (measure BEFORE building — requirement #1)

Classification runs on every bash call, so a synchronous RTK subprocess would add latency to every invocation. The proposed gate measures 200 representative calls, reporting p50 and p95, estimates 50–200 bash calls per session (planning midpoint 100), and multiplies p95 latency by that count. If estimated overhead exceeds about 1–2 seconds per session, use static matching. The design suggests that p95 above roughly 10–20 ms would usually exceed that budget at 100 calls. These values are planning thresholds, not measured results.

The default recommendation is static matching, which adds no subprocess overhead. Live classification is optional only if a real classify command exists and measurement shows it fits the budget. The exact RTK subcommand is unknown; live mode must fail open and fall back to static matching.

### 3.2 Static pattern match (default)

The proposed curated prefix list is to be derived from `rtk gain --history` and RTK documentation. Candidate commands include `git`, `grep`, `rg`, `find`, `ls`, `ll`, `cat`, `head`, `tail`, `wc`, `read`, `ps`, `du`, `df`, `tree`, `locate`, `nl`, `sort`, `uniq`, `awk`, and `sed`; the source explicitly marks these as needing confirmation. Classification would check each top-level segment’s leading token against the list.

### 3.3 Live subprocess (optional, gated)

Live mode is contingent on discovering an actual RTK classification or dry-run subcommand and passing the latency gate. It would use quiet, non-throwing invocation, with failures falling back to static classification; if that is unavailable too, the command passes through.

## 4. Rewrite Logic

The proposed v1 algorithm splits commands into top-level segments at `|`, `||`, `&&`, and `;`, respecting quoted text. It prefixes segments whose leading command is in the confirmed optimizable set, leaves other segments unchanged, and rejoins with original separators. Existing `rtk ` prefixes and `rtk:` TOML prefixes are preserved. Empty or unparseable commands pass through unchanged.

Illustrative cases in the design include rewriting `git status` to `rtk git status`, and independently prefixing both `git status` and `grep dirty` in a pipeline. `cd build && make` remains unchanged under the candidate list. Nested commands inside `$()`, backticks, or subshells are deliberately not traversed in v1; for example, `echo $(git status)` remains unwrapped. This sacrifices optimization rather than risk corrupting nested syntax.

## 5. Infinite-Loop Prevention

Rewriting can cause a second bash call, so the design requires an early structural guard: after confirming the tool is bash, return when the command begins with `rtk `. The rewritten command is then idempotently left alone on subsequent hook calls. Per-segment checks also leave already-prefixed `rtk` commands and `rtk:` prefixes unchanged. Bare `rtk` is not wrapped because it is not an optimizable leading command.

A stateful watchdog was considered but excluded from v1: the source judges the structural guard sufficient and says extra state would add reentrancy and lifetime complexity. This is a design conclusion, not runtime evidence.

## 6. Error Handling & Failure Modes

The proposal requires fail-open behavior on all paths. Missing or misconfigured RTK, invalid command values, parse failures, empty classification lists, subprocess errors/timeouts, and unexpected hook exceptions should all result in unchanged pass-through. Plugin load failure is expected to leave bash usable without rewriting. Logging is proposed as best-effort to `/tmp/rtk-guard.log`, with command contents truncated to about 200 characters to limit exposure. `RTK_GUARD_RTK_BIN` would override PATH discovery; a config file is deferred.

Documented risks include RTK changing output format or exit codes for commands it does not recognize, compressed output omitting details such as exact line numbers or full file text, stale static classification, and an agent’s need for raw output (for example, full `git diff`). The proposed mitigations are a conservative list confirmed from history, gradual expansion after task-success checks, periodic list refresh, and a possible raw-output exclusion marker; that marker is explicitly out of scope for v1. The source also notes that RTK’s Rust binary is not expected to spawn OpenCode bash calls internally.

## 7. Verification Protocol

The proposed verification compares RTK’s hook-rewrite attribution before and after deployment. Baseline collection would record total commands, explicit-prefix count, hook-rewrite count and percentage, plus session attribution. A fresh OpenCode session would exercise unprefixed representative commands, including pipeline and chain cases.

The stated success target is more than 20% of new-session optimizable commands attributed to hook rewriting, a clear rise from the cited 0.6% baseline, with no `rtk rtk …` entries, no perceptible slowdown in static mode, and no plugin load errors. The source also defines success qualitatively as the majority of optimizable test-session commands being attributed to hook rewriting. These are proposed criteria; the document reports no implementation or test outcome.

## 8. Implementation Plan (ordered, with dependencies)

The ordered plan begins with latency measurement, then a mutation smoke test using a harmless marker. If mutation does not affect execution, the design says the approach is invalidated. Subsequent proposed steps are the hook skeleton and loop guard; static list and segment classification; rewrite logic; fail-open handling; path override and logging; optional gated live mode; and the before/after verification protocol. The sequence treats mutation validity and loop safety as the main early risks.

## 9. Risks & Unknowns

The key unresolved issue is whether mutating `output.args.command` changes the executed bash command (FIN-02 remains supported, not validated). Other stated risks are RTK behavior and output fidelity, unhandled nested command substitutions, concurrent hook invocations, drift in the static list, and lack of a v1 raw-output bypass. The design recommends testing mutation first and wrapping only commands shown beneficial by RTK history.

## Appendix A — Relationship to `crosslink-guard.ts`

Both designs use `tool.execute.before` and a bash-interception skeleton. `crosslink-guard.ts` reads arguments and may block by throwing; the RTK proposal mutates `command` and must never throw on normal bash calls. Its static default avoids subprocess work on the hot path, unlike the cited crosslink pattern. The mutation, fail-open model, and structural infinite-loop guard are the substantive differences.
