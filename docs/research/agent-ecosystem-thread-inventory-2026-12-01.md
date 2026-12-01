---
title: Agent Ecosystem Thread Inventory and Research Triage
version: 0.1.0
program: ASES
layer: Research
document_type: Registry
status: Experimental
authority: Experimental
canonical_repository: ases
related_documents:
  - docs/research/agent-tooling-and-permission-enforcement-reviewed.md
  - docs/research/Paseo Role Capability Matrix.md
  - findings/codegraph-operational-repair-2026-12-01.md
last_updated: 2026-12-01
---

# Agent Ecosystem Thread Inventory and Research Triage

## Scope and evidence

Primary discovery source: [November 22–23 2026 thread](https://bsky.app/profile/thebadcode.com/post/3n2wcyc7d3k22), AT URI `at://did:plc:4vvaxwovyg4yo4n7dyyncaiu/app.bsky.feed.post/3n2wcyc7d3k22`. Complete available thread **text** retrieved through ATProto Reader on 2026-12-01. Media selection was partial (12 included, 1 omitted); screenshots were not audited. This is an inventory of textual mentions, not a source audit, endorsement or validated security claim. Product names/roles below are attribution or provisional identification, not verified implementation semantics. Keep aliases together; separate multiple components when independently relevant. Preserve dismissed candidates and rationales. Exclude pure jokes, unrelated discourse, unnamed social-media business examples and generic hardware trivia from independent project queues, but retain contextual infrastructure and unidentified custom systems. No verbatim private archive material.

Operator clarification 2026-12-01: Polytoken injection research started (closed source); T3 Code studied; OMP, Herdr, Rex briefly examined; OpenCode used operationally but current v2 plugin architecture not deeply investigated; memory/review and ATProto infrastructure groups unfamiliar. Paseo has substantial existing research. Prior file search found historical OpenCode/Crosslink reviewed record, NOT a current v2 audit. Other familiarity labels are provisional until topic register/archive reconciliation. No adoption decision, new execution engine, kernel change or external deployment. Unified Workspace remains independent, provider-neutral and chat-first; architectural comparisons are evidence, not instructions.

## Inventory of named and custom solutions

Codes: N = unfamiliar/new lead, U = prior coverage unknown, B = brief prior study, S = studied, A = active targeted investigation, O = operational familiarity, C = contextual/general infrastructure. All N/U entries are pending identity and relevance triage; C entries provisionally retain as context unless agent-specific novelty emerges. No elimination yet.

### Agent runtimes, harnesses and coordination

| ID | Mention/alias | Exposure | Research question |
| --- | --- | --- | --- |
| H01 | Amp | B | Thread continuity, isolation, delegation, model routing, plugin/SDK boundaries; [docs](https://ampcode.com/docs) |
| H02 | DeepSeek Harness | U | Plugins, session state, hooks, local inference; resolve official source |
| H03 | Oh My Pi / OMP | B | Current plugin and permission boundaries |
| H04 | Pi | U | Harness extensibility, portability and cross-provider coordination |
| H05 | pi-durable-claw | N | Always-on agent deployment; [candidate repository](https://github.com/mgabor3141/pi-durable-claw) |
| H06 | T3 Code / t3 / t3code | S | Recover prior study before delta inspection |
| H07 | Paseo | S | Recover existing adapter/permission studies; delta only |
| H08 | Polytoken | A | Continue existing closed-source prompt-injection investigation separately; black-box evidence only where permitted |
| H09 | Orca | U | Identify project and independent supervision/runtime design |
| H10 | Maki | U | Identify exact harness |
| H11 | Claude Code / CC / Claude | O | Existing baseline; no generic product review |
| H12 | Codex / official Mac app | O | Existing baseline; distinguish runtime from interface |
| H13 | Heavily customized unnamed harnesses | U | Reported long-term customization and trade-off with all-in-one tools; no source identified |
| H14 | Unnamed local/remote harness configuration | C | Model hosts, gateway, remote execution and independent environments; contextual pattern |
| H15 | Unnamed DeepSeek-as-Claude compatibility configuration | U | Identify adapter semantics; no assumption of equivalence |

### Independent memory and review

| ID | Mention | Exposure | Research question |
| --- | --- | --- | --- |
| M01 | Kaibo | N | [Candidate source](https://github.com/tobert/kaibo); reviewer MCP authority, read/write isolation, reviewer model/configuration, indirect effects |
| M02 | Skepsis | N | Identify precise project from author's context; review independence and outputs |
| M03 | Engraphis | N | [Candidate site](https://engraphis.com/); ingestion, retrieval, provenance, invalidation, persistence |
| M04 | ctx / ctx.ist | N | [Site](https://ctx.ist/); portable context, ownership, token budget, stale-state handling |
| M05 | Unnamed custom memory system | U | Participant reports previous system was more reliable; no design disclosure |
| M06 | Recursive automated multimodel review | N | Reported workflow, not necessarily a named product; compare enforcement and stopping conditions |
| M07 | Remote independent dev/test environments | C | Reported practice; compare existing isolation research only if novel |

### ATProto infrastructure and authorization

| ID | Mention | Exposure | Research question |
| --- | --- | --- | --- |
| A01 | did.bot | N | [Profile](https://bsky.app/profile/did.bot); per-agent DID/account, key custody, recovery and revocation |
| A02 | Vibescrobble | N | [Profile](https://bsky.app/profile/vibescrobble.com); status schemas, attribution, visibility and stale signals |
| A03 | ATGC | N | [Profile](https://bsky.app/profile/atgc.codes); multi-tenant commits, attribution and grant boundaries |
| A04 | Tangled | N (as agent infrastructure) | [Site](https://tangled.org/); collaboration permissions, repositories, agent identities and PRs |
| A05 | Collaborator-grant microservice | N | Identify source/authorization interface; scope and revocation |
| A06 | GNOME extension for incoming Tangled PRs | N | Identify repo from participant link; visibility for unobserved subagents |
| A07 | IaaS workload identities | N | Reported credential-less workflow; distinguish identity from credentials, grants and runtime model |
| A08 | Unnamed prospective OSS IaaS | U | Identity unresolved; no access or release claim |

Participant deployment [permadeath.com](https://bsky.app/profile/permadeath.com): self-reported AWS Organizations/multi-account, Terraform disposable EC2 m7a.4xlarge, Nix provisioning and Tailscale, dozens of agents, Rust workload 8–12 agents/box, model subscriptions/credits as limiting resources. These are anecdotal observations, not measured ASES capacity or verified grants. Investigate as one composite case as well as individual components.

### Interaction and session tooling

| ID | Mention | Exposure | Research question |
| --- | --- | --- | --- |
| I01 | Herdr / Herdr Desktop | B | Agent-aware multiplexing; prior research first |
| I02 | herdr-core | B/U | Distinct runtime interface, remote service boundary |
| I03 | Herdr Android app | U | Cross-device interaction |
| I04 | Rex | B | Agent-aware terminal multiplexer reportedly based on Ghostty; verify source |
| I05 | Sesh / sesh.codes | U | [Site](https://sesh.codes/); exact identity and layer |
| I06 | Albedo / albedo.sh | U | [Site](https://albedo.sh/); resolve experimental environment |
| I07 | OpenUI / openui | U | Exact project ambiguous; no automatic association with unrelated similarly named projects |
| I08 | Mew / mew.computer | U | [Site](https://mew.computer/); partly joking recommendation, resolve capability |
| I09 | Hunk | U | Change inspection; identify project |
| I10 | tmux | C | send-keys cross-agent messaging, session persistence; evaluate only agent-specific extension |
| I11 | Zellij | C | Terminal multiplexer |
| I12 | Eternal Terminal + unnamed Rust port | U | Identify port; remote multi-host session continuity |
| I13 | Unnamed Herdr-style tmux sidebar | U | Custom session/status UI, source unknown |
| I14 | Unnamed custom text editor | U | Participant-built replacement for Zed; no source provided |

### Supporting developer environment and context

| ID | Mentions (aliases grouped) | Exposure | Disposition rationale |
| --- | --- | --- | --- |
| D01 | Jujutsu / jj; Fork; Worktrunk | C/U | VCS and worktree workflow, investigate agent-specific semantics only |
| D02 | ah; customized Tangled fork of ah; Jira; GitHub | U/C | Work tracking and alternate interaction; ah source to identify, Jira/GitHub baseline |
| D03 | Zed; VS Code; Claude Code extension; Agents window; Neovim/nvim; TextMate | C | Editor baseline; agent integration only if novel |
| D04 | DataGrip; LazySQL | C | Database client tools |
| D05 | Ghostty; Kitty; Zsh; Oh My Zsh | C | Terminal/shell baseline |
| D06 | mise / mise-en-place; asdf; Nix; nix-darwin/darwin-nix | C | Environment and provisioning |
| D07 | Yazi; zoxide | C | Filesystem/navigation |
| D08 | Paneru; Niri | C | Window-management tooling |
| D09 | Docker; AWS Organizations; AWS EC2 (m7a.4xlarge); Terraform/tf; bootc | C | Isolation, provisioning and immutable image delivery; investigate specific identity/isolation claims |
| D10 | Tailscale | O | Existing remote-networking baseline |
| D11 | Ollama; OLLAMA_HOST; unnamed cloud/local model gateway | C | Local/remote inference routing; actual identity and resource policy distinct |
| D12 | usage | U | Exact tool ambiguous; possible usage telemetry; identify before deciding |
| D13 | Cargo; Homebrew; AGENTS.md | C | Installation/instruction conventions, not independent agent runtimes |
| D14 | OS X/macOS, Linux, VPS, old laptop, Mac Studio, Neo, Mac, Duo/iPad, Android | C | Execution and interaction hosts; not independent research products |
| D15 | Claude Ultra, DeepSeek credits, Opus 5.5, Astra 6.2, Gemini 4 Neon, Anthropic/OpenAI/Google models | C | Participant-reported model and funding routes; not validated names/entitlements or authorized ASES routes |
| D16 | [Historical setup gist](https://gist.github.com/aclarknexient/0ffcb98aa262c585c49d4b3f3ae24019) | C | Older setup reference, reportedly stale; not current policy |

### Supplemental leads (not direct thread mentions)

| ID | Candidate | Exposure | Rationale |
| --- | --- | --- | --- |
| X01 | OpenCode 2.x | O | User requests current upstream plugin architecture dive. Older fork/guards evidence is historical, not v2 evidence. |
| X02 | Pi Durable / Chord | U | Prior discovery pass identified these as related persistence/runtime leads; independently verify source and relationship before claiming capability. |
| X03 | OMP watchdog/reviewer port to DeepSeek Harness | U | Prior discovery lead, needs provenance and source verification; not explicitly in thread. |

## Research queue and decision gates

1. **Least familiar first**: M01–M04, A01–A08 (including composite deployment), then other N/U leads (Maki, Sesh, Albedo, OpenUI, Mew, ah, Hunk, usage, pi-durable-claw, DeepSeek Harness, Orca, Pi/Durable/Chord and unidentified custom components). Within this tier favor exact-source identification and potentially distinct mechanisms; unidentified projects remain unresolved rather than invented. Context-only items receive lightweight triage, not automatic deep dives.
2. Briefly examined/active: Amp, OMP, Herdr/Core, Rex; Polytoken retains its active separate investigation and closed-source evidence boundary. Avoid redundant work by reconciling prior topic records first.
3. Previously studied/operational: T3 Code and Paseo delta review only where new questions warrant it; OpenCode v2 dedicated architecture investigation despite operational familiarity; historical OpenCode/Crosslink evidence is not current implementation authority. Other operational baselines only as necessary.

For each candidate, record exact identity, first-party URLs, release/ref and license where available, prior research links, evidence of distinct mechanism, scope of unanswered questions, disposition (eliminate/defer/deep dive), rationale and cheapest falsifier. Separate documented/source-derived/runtime-observed/participant-reported statements; explicitly list what was not tested. Elimination means no further work in this sweep, not product invalidity. Closed-source claims cannot become AST claims; use documented interfaces and authorized bounded observation. Do not treat familiarity as proof of correctness, or marketing as implementation evidence. Never infer direct correspondence to kernel enforcement from an application-level mechanism.

## CodeGraph as research instrument

Read current [CodeGraph CI research skill](../../skills/current/codegraph-actions-repository-research/SKILL.md) before any invocation. Existing production qualification WNASES-52; parallel portable-CI candidate WNASES-54 is not silently promoted. Use public source targets, exact approved engine/revision and production route only after verifying current skill. Select questions and direct-source oracle before indexing. Record source pin, run ID, operation/args, retrieved artifacts and engine provenance; inspect exact definitions, caller/callee and path edges against source, negative controls and duplicate/ambiguous symbols, language coverage (TS/Rust/other as actual targets warrant), fresh/restored parity, truncation/pagination, result omissions and malformed/empty responses. A green CI job or graph count alone is not evidence of semantic completeness. Check actual source on disagreement. Route actionable instrument defects to the existing CodeGraph workstream, without changing the recipe in this research task. No need for AST on docs-only, closed-source or eliminated candidates. No paid overflow or new provider permissions.

## Checkpoint

Initial inventory only. No candidate source audit, AST job or experiment in this turn. Candidate URLs noted above are leads from the thread or earlier discovery, not all freshly verified. No repository history or topic register coverage exhaustively reconciled; current direct user familiarity corrections preserved as such. Resume with independent reviewer/memory first-pass identification, then ATProto deployment. Durable owner: ASES research; relevance to independent Unified Workspace and ATProto projects should be linked when findings justify it. Operational checkpoint WNASES-56. No implementation or adoption authorized.
