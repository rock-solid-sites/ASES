---
name: compact-prompt
version: 1.2.4
description: Select current task-relevant ASES prompting and preparation methodology before drafting any agent handoff, launch brief, Work Unit packet, or autonomous engineering assignment.
status: current
---

# ASES task prompts: select governing context before compression

**Entry condition:** When the requested deliverable is an ASES prompt, task packet, autonomous-run launch brief, builder/reviewer brief, or instructions for another agent, read **this current skill before drafting**, even if the user never says the word "prompt". A short prompt is not evidence that the right methodology was considered. Source selection follows the **requested work**, not a fixed legacy document list or the duration of the run.

## Task-dependent source admission

| Requested work | Required current material **before finalizing** | What not to do |
| --- | --- | --- |
| Single bounded handoff / simple edit | This skill, plus the actual target and governing local constraints | Do not load every skill or compile a trivial task |
| Autonomous multi-agent engineering campaign, orchestrator assignment, or multi-hour delegation | This skill **and** `skills/current/workflow-orchestration/SKILL.md`; consult `skills/current/agent-launch/SKILL.md` for actual dispatch, model/host/funding authority | Duration alone does not imply a frozen build packet. Preserve requested orchestrator-only/worker boundaries; never have a receiving agent select its own model |
| **Substantial bounded implementation** where requirements, interfaces, tests and decisions can be settled before the builder works, or a request specifically for an Implementation Packet | This skill, `skills/current/compile-build/SKILL.md` **and the full current canonical** `docs/methodology/ASES Bounded Project Build Method.md` | Do not claim a compiled/frozen packet without reading and applying the canonical method. Do not give the builder an unfrozen design and call it compiled |
| Open-ended research or architecture-dependent implementation | This skill and the appropriate current workflow guidance; identify the authorized parent objective and initial relevant question or decision; allow independent successor inquiry for an ongoing research assignment, subject to applicable experiment admission | Do not force pre-build compilation before relevant facts are known |
| Independent reviewer assignment | This skill and `skills/current/review-launch/SKILL.md`; select only the claim, evidence and clean-room context needed | Do not pass a builder's whole process packet to a blind reviewer |

**Composite tasks select the union of applicable current sources.** For example, a five-hour autonomous engineering campaign may need workflow orchestration for the parent and the canonical bounded-build method **only for independently bounded build units** within that campaign. Parent coordination instructions are not a substitute for a worker's implementation packet, and the worker's packet is not a reason to make the parent read code.

The [earlier prompting variants and reasoning record](../../../docs/historical/Skill%20and%20Review%20Design%20History.md) and `docs/research/pre-build-compilation/Strategy-to-Builder Integration Packet Method - Derivation.md` are historical evidence, **not active prompting authority**. Historical PRs or packets referring to those paths do not require loading them for a current launch. The canonical bounded-build methodology remains active at the path above; do not confuse it with its non-normative derivation.

**Experimental assignments:** Apply the [canonical experiment and decision admission procedure](../../../docs/methodology/ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md#experiment-and-decision-admission) when preparing a new decision-oriented or exploratory experiment. Freeze the smallest registration and bind any review excerpt to its full revision. A prompt is not admission authority; routine authorized checks do not require a fresh experimental packet.

**Canonical cross-task information method:** `docs/methodology/ASES Task-Scoped Information and Handoff Method.md` governs source admission, authority/override resolution and evidence transfer across agents. Apply it **when task context spans several governing sources, competing instructions, exceptions or role boundaries**. For a trivial single-source edit, this skill and the exact target ordinarily suffice; do not make reading the full methodology a universal startup ritual. The method defines information obligations, not mandatory files or a graph service.

**Credential enrollment or delivery:** When the task requires adding, renewing or transferring a secret, retrieve the [canonical Secret Enrollment and Delivery Policy](../../../docs/methodology/ASES%20Secret%20Enrollment%20and%20Delivery%20Policy.md). Reuse working credentials and broad trusted-development access; prefer the simplest effective delivery mechanism. For genuinely required human input, use a single local hidden-input interaction or native credential-entry UI. Do not reopen accepted scope or invent extra precautions. This is task-specific, not an additional universal startup read.

## Compilation checks

1. Identify the operation (orchestrate, recon, implement, verify, review, synthesize), exact target/source revision, receiver role, parent objective, settled user constraints and applicable trust boundaries, source ownership, completion condition and evidence destination. For retained artifacts, establish the final home, authority/status and any temporary workspace/disposition before work; include the latest verified remote checkpoint/resume pointer when handing off ongoing work. Apply the canonical method's destination-first section when these obligations need elaboration.
2. Check whether the task is exploratory or sufficiently bounded for pre-build compilation. If compilation applies, actually read the canonical method; reduce the builder's remaining design choices, reuse known mechanisms, preserve exact behavior and specify verification. If it does not apply, do not manufacture a packet.
3. Select only relevant governing rules and evidence. A source link, existing file or historical title is **not proof it was read**, current or authoritative. Expand context only where it could materially change execution. For ongoing work apply the [strategic relevance and continuation policy](../../../docs/methodology/AI%20Orchestration%20Guide.md#strategic-relevance-and-continuation): preserve governing question-selection constraints and distinguish branch closure from parent completion.
4. Specify caller-side capabilities, approved provider/model/account/funding route and stop conditions for actual launches, using `skills/current/agent-launch/SKILL.md`. Never put the receiver's model identity in its prompt or delegate model choice to the receiver.
5. Render the smallest independently reviewable task: goal, selected context, boundaries, observable result, verification, durability and stop/escalation conditions. Use references to pinned canonical/project sources rather than transcribing unrelated history.
6. **Readiness gate:** If a task-relevant current source was not retrieved or a prerequisite decision remains unresolved, label the brief **PRELIMINARY / NOT READY TO DISPATCH** and name that specific gap. Do not claim the prompt is ASES-compiled merely because it is concise or because an obsolete source was consulted.

## Compress only after selecting the right context

Preserve the user's chosen target, behavior and established execution path before optimizing. Distinguish required, preferred and already authorized fallback routes when that affects execution; verify the selected route before proposing another. A failed lookup in the wrong environment does not establish absence in the intended one. Resolve consequential operator-known intent with one useful question only if not already known and cheaper than investigation; verify live-state claims with the smallest relevant test.

Prefer the desired operation and acceptance condition over lists of unrelated forbidden alternatives. Omit restrictions only when enforcement is verified, and omit facts only when supplied or reliably retrievable by the receiver. Avoid implementation anchors unless established evidence or the task itself requires them. Do not ask an agent to verify its own model, reasoning effort or subscription/session allowance. Caller-only metadata belongs in the dispatch record; include a time/resource limit in the brief only when it changes the assigned work. Do not reopen settled design merely to make a prompt self-contained.

For reviews select domain and epistemic mode using the [AI Orchestration Guide](../../../docs/methodology/AI%20Orchestration%20Guide.md#review-modes-and-provenance). A frozen implementation claim needs the artifact and minimal defining evidence, not the builder's story; exploratory design criticism can legitimately use broader context. Formal eligibility and isolation are established by the caller, not the reviewer.

**Verification limit:** These are caller-followed source-selection rules, not a guaranteed automatic skill invocation or prompt-loader hook. Keep a brief source/revision receipt in the coordinating issue or launch record; do not clutter the receiving agent's prompt with all routing metadata.
