---
title: Why the three-primitive design includes ORDER
version: 1.0.0
program: ASES
layer: Research
document_type: Decision Record
status: Historical
authority: Derived
canonical_repository: ases
last_updated: 2026-12-28
---

# Why the three-primitive design includes ORDER

[Project decisions](../../DECISIONS.md) · [Current constraint](../../architecture/Execution%20Engine%20Vision.md#order-and-internal-time) · [Research index](README.md)

**Settled for Versus/Rust v1.1.** The design explicitly assigned temporal and causal control to ORDER alongside ISOLATE and CONNECT. The review tested whether a design could govern execution without hiding another mechanism inside those names. It reached a specification ready for implementation. The minimum number of primitives for every possible Kernel-0 remains a different question.

## The case that distinguishes the designs

A request begins under a live grant. Withdrawal and commitment then compete.

| Protected decision order | Required outcome |
| --- | --- |
| Withdrawal takes effect first | The pending operation cannot commit under the withdrawn grant, even if its initial check passed. |
| Commitment takes effect first | The committed result stands. Its reply can arrive after withdrawal. |

A list of who was connected at the start gives the same answer in both cases. A correct implementation must distinguish them at the effect boundary. [Later verification work](W6-decision-and-reply-order.md) explains why delaying only the reply fails to test the first case.

## 1. The two-primitive challenge

The August 28 review asked whether isolation and explicit connections alone could support the proposed substrate. Five responses disagreed about counting but exposed the same omission in a static account of authority.

| Review | Where the missing behavior would live |
| --- | --- |
| GLM-5.3-Flash | Two permission constructors still need a transition rule. It used TICK for the rule governing motion, metering and atomicity. |
| Qwen-3.8-Max | Two can suffice if CONNECT includes typed, metered and revocable leases. |
| DeepSeek V4 Pro 0813 | A separate RUN governs execution, preemption and time limits. |
| Muse Spark 1.2 | Two rich definitions can bundle the behavior. Separating space, time and binding exposes three mechanisms. |
| Kimi K2.6 Instant | Temporal allocation and preemption need separate treatment because execution consumes capacity over time. |

**Decision.** The owner proposed making time explicit because some events must wait for others. The next challenge named that responsibility ORDER. Treating the first round as a unanimous vote for TICK loses both the disagreement and the reason for the second round.

## 2. The three-primitive challenge

The revised question explicitly allowed a fourth mechanism if the reviewers could identify a guarantee the three could not supply. The responses distinguished the confinement question from the full physical machine.

- GLM-5.3 accepted authority closure subject to explicit initial authority and enforcement assumptions. Kimi defended a three-primitive construction.
- Qwen challenged finite-resource governance. DeepSeek challenged physical timing, accounting and preemption under a purely causal reading of ORDER.
- Muse required resources to be represented explicitly and ORDER to supply an indivisible decision point for affected operations. Merely recording that one event preceded another would leave a stale admission race.

The practical consequence was a stronger test specification. Represent finite resources, identify the trusted steps, and expose any extra primitive needed by the implementation. Counting method names alone cannot answer the question.

## 3. Review of the build plan

The next reviews attacked whether a builder could pass the tests without demonstrating the disputed behavior. They identified missing initial conditions, ambiguous commitment and a loophole in which the builder could serialize all operations. A meaningful test must leave an operation pending while an authority change intervenes. Recheck its authorization at commitment and include a case that should succeed.

The v1.1 launch review then narrowed the remaining issues to specific choices about reclamation, execution rights, epoch changes and privileged timer inputs. A further Gemini 3.6 challenge raised shared-resource reclamation, destruction during live execution and revocation after transfer. The owner reported subsequent clearance from Gemini and Muse. Those reports concern readiness to build.

## 4. What the final brief fixed

- A fence establishes which affected operations may still commit. A previously observed permission alone is insufficient.
- ORDER epochs track fence and destruction commitments. Hardware ticks have a separate event sequence. Counting epochs cannot measure seconds or guarantee fairness.
- Removing a final incoming grant cannot manufacture reclamation authority. Transfer preserves the applicable derivation ancestry. A live operation must be unable to affect an object before reclamation.
- If the builder needed an additional trusted mechanism, the brief called for reporting the concrete failure instead of embedding it silently.

## What would change this decision?

Reuse the ordering requirement for the same guarantees. A proposed simplification must still distinguish the two histories above. A stronger claim about wall time, physical stopping or fair service needs its own assumptions and evidence. The [September semantics](https://github.com/rock-solid-sites/ASES/blob/741abfb905a270a90cab62213cf74fcda257b223/docs/research/kernel-0/Kernel-0-Abstract-Semantics.md#authority-and-order) requires coherent order for interacting decisions while leaving independent changes unordered.

**Evidence basis.** Retrospective synthesis of the August 28 two-primitive response set, three-primitive challenge, build reviews and final Versus/Rust v1.1 brief. The initial five submissions and later discussion were inspected. Some later verdicts survive here as participant reports. This record neither reproduces private discussions nor claims a passing implementation.
