---
title: Continuing work without resident Executions
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - docs/research/kernel-0/Kernel-0-Evidence-Packet.md
  - docs/research/kernel-0/Composing-a-continuing-owner-with-separate-effects.md
  - docs/research/kernel-0/When-recovery-must-make-progress.md
last_updated: 2026-12-01
---

# Continuing work without resident Executions

Durable work can remain inactive until an authorized invocation. A stronger promise can make progress due even after the caller has disappeared. Under persistent enabling conditions a shared service can discharge that promise without keeping an Execution for each Work Unit. A promise keyed to a transient external occurrence additionally needs evidence of the occurrence to survive until the service can use it. [Work Unit requirements](Kernel-0-Evidence-Packet.md) · [Progress obligations](When-recovery-must-make-progress.md)

## Two contracts for a waiting Work Unit

Fix a finite set of continuing obligations, each carrying a protected identity and descriptor across the permitted loss of every Execution. The descriptor governs a single irreversible discharged effect. Assume the actual effect guard serializes attempts and retains exact disposition within the declared failure model. These assumptions are at the logical boundary. Dormancy does not weaken them. [Continuing owner and effect guards](Composing-a-continuing-owner-with-separate-effects.md)

One contract promises readiness to handle the next authorized invocation. No unsolicited effect is owed during a history without invocations. An external condition affecting that reply can be checked at the invocation or actual effect cut, as appropriate.

Another contract promises eventual discharge after the relevant condition holds, under stated service and custody assumptions, even if no Execution returns. It matters whether the external condition must still hold at the discharge or whether a qualified earlier occurrence suffices. The following construction covers a persistent prerequisite. The separating history covers a promise triggered by a transient occurrence whose once-observed proof remains valid.

## Discovering persistent eligibility after dormancy

Assume every unsettled durable descriptor can be enumerated by a shared recovery service. Once the prerequisite becomes true for an obligation it remains true until discharge, and remains discoverable on an actual qualified read. After any allowed outage assume repeated complete visits to the finite live set, a qualified gate, a fair service opportunity, and that pending descriptors cannot be lost or dropped from enumeration. A shared service visiting those descriptors can check the prerequisite and replay the exact discharge through the protected effect guard. A true prerequisite persists to a visit, and a discarded service attempt preserves the pending descriptor for later visits. An interleaving of duplicate visits still allows at most one protected effect. Service fairness and a persistent externally meaningful enabling condition must be supplied in addition to safety. Per-Work-Unit timers, queues and resident Executions are optional representations for these premises.

A separate notification path can speed discovery without becoming a correctness premise if a qualified visit will still occur. If a service instead relies entirely on changes delivered by a subscription, a check followed by later registration is insufficient. An external false-to-true transition between the two can produce a permanent true state and no delivered notification. One sufficient registration pattern installs a surviving subscription before taking a qualified sample, and after installation remembers any noticed transition until the obligation can be rechecked. An earlier persistent transition appears in the sample. A later transition is covered by the retained notification. This argument requires no gap between the two coverages, reliable identity binding, and preservation across the allowed service suspension. If publication of the obligation itself can race registration, recovery still needs authoritative enumeration or a registration operation with equivalent coverage from the promised start.

## Short-lived events demand a different observable

Assume two sleep histories have identical retained data, grants, callbacks and observations after wake. In the first, a condition briefly became true while no observer captured it. In the second it stayed false. Suppose the reference requires eventual discharge in the first and excludes that effect in the second. Take identical future admissible inputs. Every recovery step proceeds from the same acquired evidence in both histories. Even arbitrary delay or randomized choices cannot guarantee distinct outcomes on the identical inputs. A complete scan of retained descriptors after wake does not restore the occurrence.

The required distinction can be supplied by a qualified external latch, a replayable event stream with coverage reaching back to the earliest eligible event, or a service assumption guaranteeing capture of each required occurrence. If an occurrence is transient and the action itself must occur during that window, evidence retained afterwards still cannot satisfy the timing contract. The service then needs a bound connecting actual eligibility, capture and effect completion, or a primitive acting while the condition holds. The packet's eventual continuity requirement alone establishes no such bound.

For a bounded cohort of k independently triggerable exact obligations, suppose any subset of their transient triggers can occur before the service resumes and all current external observations are then equal. If the service must discharge each identity exactly when it received its trigger, these subsets require at least 2^k reachable surviving evidence configurations across all trusted inputs. The proof compares any two subsets at one differing obligation. One protected trigger bit per obligation meets the bound for this fixed cohort if matching and once-only effects are supplied. It says nothing about capacity under repeated triggers or changing cohorts. A shared service can read that evidence on demand even when no Execution survived.

**Disposition.** The minimal profile does not need to make process liveness a property of an Attachment Point. A profile promising autonomous progress must expose its persistent enabling condition or a qualified retained occurrence and identify who guarantees discovery. A notification can be derived or best effort whenever a sufficient authoritative source remains discoverable. The distinction affects which work can be safely inactive and which asynchronous obligations must keep evidence charged to their owner.

**Basis and cheapest falsifier.** This is a hand construction and indistinguishability result. A discriminating history loses the last Execution just before an independently permitted external occurrence, waits until external levels return to their earlier values, and then resumes only the shared service. A positive control leaves an input that is durably discoverable or proves event delivery from before the allowed trigger. The actual runtime scheduler, latency and external capture remain outside this qualification. No new experiment was run.
