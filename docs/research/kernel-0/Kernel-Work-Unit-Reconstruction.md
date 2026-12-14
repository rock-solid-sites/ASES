---
title: Kernel-0 and Work Units — a mathematical reconstruction
version: 0.1.0
program: ASES
layer: Research
document_type: Research Argument
status: Experimental
authority: Derived
last_updated: 2026-12-14
---

# Kernel-0 and Work Units | A mathematical reconstruction

**ASES research note · 14 December 2026 · Proposed, derived, for review**

**Question.** Can one authority mechanism support durable, bounded work with replaceable executors? Yes for the abstract safety contract below. A generic guarded transition system can implement the specified Work Unit observations. Its policy, current evidence and enforcement paths remain part of the trusted argument. This construction gives no proof of a unique smallest Kernel or of a conforming native implementation.

The strongest discriminator is a request that crosses a replacement. A delayed reply to an earlier commitment may still describe success. A delayed request that has yet to commit must face the new authority. A surviving record of past success alone cannot decide who may act now.

**For the prior-work audit and new minimum, see section 8.** Sections 1–7 reconstruct the requirements and conditional argument. Section 8 uses the later experimental owner.

## 1. Scope and evidence

The [requirements packet](https://github.com/rock-solid-sites/ASES/blob/c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba/docs/research/kernel-0/Kernel-0-Evidence-Packet.md) supplies the baseline. The [September reduction](https://github.com/rock-solid-sites/ASES/blob/741abfb905a270a90cab62213cf74fcda257b223/docs/research/work-unit-0/Work-Unit-0-Foundational-Reduction.md) supplies a stronger bounded-object interpretation and histories T1–T10. Its containment and disposition rules are explicit choices here. The later [position analysis](https://github.com/rock-solid-sites/ASES/blob/c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba/docs/research/kernel-0/Independently-replaceable-work-unit-positions.md) explains why a continuing executor-facing position can be required even when there is no dedicated stored object for it.

| Contract | Required observation | Deliberately left open |
|---|---|---|
| Baseline | Work identity, accepted contents and required positions survive executor loss. Invalid actions have no partial protected effect. | Storage failure, arbitrary external action and scheduling fairness |
| Selective replacement | Replacing a position excludes its former tenure while preserving independent positions. A valid, enabled successor can act. | Physical concurrency, representation of identity |
| Bounded work | All actionable crossings, including inbound access, obey current grants, restrictions and joint capacity. | Actual process isolation and mediation technology |
| Recovery extension | After a named failure, reopen only from a coherent current view or stay sealed. | Availability under lost evidence |
| Effect extension | Distinguish preparation, irreversible effect and observation of prior outcomes. | External cancellation and exactly-once delivery without a sink contract |

An enabled operation submitted at its decision point must receive the specified outcome. This rules out a machine that rejects everything. It makes no promise that a scheduler will deliver the operation. No semantic judgment about the quality of accepted work is included.

## 2. One abstract machine

Let H be admitted histories and s = view(h) the observations sufficient for the selected contract. A decision receives a request r and trusted evidence e, including any authenticated origin, current restrictions and relevant external facts. The caller may supply arbitrary candidate bytes. It cannot make them trusted by assertion.

For the deterministic reference fragment fix a policy P. Define a partial function plan_P(s,r,e) yielding a **whole** successor and reply when enabled. The protected transition is

    step(s,r,e) = (s', reply)   if plan_P(s,r,e) = (s', reply)
                = (s, refused)  otherwise.

An authorized historical query returns (s, prior outcome). Local settlement repair, if desired, is a separate guarded change. An invalid proposal cannot be silently changed into an authorized subset. If a fact can change the decision, it must be available under a stated trust contract, encoded in state, or excluded by the environment.

**Order.** For this construction choose one serial order of protected decisions extending real-time precedence and actual effect dependencies. Concurrent operations can be placed in either order where both are legal. Decisions that commute may be realized independently if the combined observations still admit that order. This is a sufficient specification device. It imposes no global clock or particular locking scheme. Where replacement commits a fixed prefix, its reply must bind that prefix or equivalent protected evidence. A later choice of a convenient order for completed calls is weaker.

**Trust.** Assume complete mediation, authentic evidence bound to the actual proposal, an initially valid view, indivisible guarded commitment for the stated observation surface, and logical primitives satisfying their contracts. The policy and the mechanism that binds evidence to commitment must themselves be protected. Moving the policy to an untrusted caller defeats this construction.

## 3. Interpret the machine as a Work Unit

Use a mathematical view for reasoning. Each coordinate can be derived, distributed or encoded jointly.

| Coordinate | Meaning |
|---|---|
| W, C(w) | Existing work identities and accepted contents, including the empty case |
| P(w), L(w,p) | Stable positions and the currently eligible tenure at each position, or vacant |
| G, B, M | Explicit grants, boundary restrictions and separately granted management rights |
| parent, U, cap | Optional containment forest, accounted resource use and joint limits |
| S | Independent seals or other restrictions on activity |
| D | Where required, outstanding obligations, exact operation bindings and historical outcomes |

A tenure identifies an interval of eligibility. Reattaching the same process can create a different tenure. A position is the continuity of the question “who may act here?” across those intervals. An empty, inactive Work Unit with no grants still exists. No live process is required to witness its existence.

For a fresh append at (w,p) with authenticated tenure t and exact proposal a, require simultaneously

    w exists, p belongs to w, L(w,p) = t and t is nonvacant
    a has an explicit applicable grant and satisfies its scope
    every applicable seal and boundary permits a
    post-use is feasible across all affected resource owners
    the operation is fresh under the selected retry contract.

Apply each condition to the same protected decision. For a resource with additive reservations require Σ use ≤ capacity across all claimants, counted once per obligation. With capacity one, two children requesting one each can pass separate local tests and fail the joint test. A resource allocation alone creates no usable permission.

For containment, effective rights are local grants intersected with the applicable filters along the current path. Add separately scoped vetoes by intersection where required. A parent can restrict a child without granting it any rights. Management is separately authorized and subject to its own restrictions. A subtree alone cannot encode crossing scopes such as {a,b} and {b,c}.

## 4. Construct the transitions

Each row is a case of plan. Require current authorization for every affected object, including management changes. Unmentioned coordinates stay fixed. Reject the entire proposal when its conditions fail. These are reference choices, with conservative restrictions where the source leaves policy open.

| Operation | Guard and whole effect |
|---|---|
| Create | Authorized creator, fresh non-confusable identity, permitted parent and feasible allocation. Install an empty bounded object with declared positions vacant and no implicit grants. |
| Delegate | Verify current right to delegate and bound scope, duration and onward delegation. Install only the declared grant. Recheck live dependencies on use. Transfer additionally withdraws the old right in the same decision. |
| Attach or replace | Require management authority, expected current position value and an eligible, distinguishable successor. Change L(w,p) alone. Grants reserved for an old tenure do not migrate. Successor access needs a position grant or separately authorized grant. |
| Append | Under the fresh-use guard append exactly a to C(w), updating any required accounting and operation binding together. Candidate preparation alone changes no accepted content. |
| Suspend or resume | Add an authorized seal or remove only the named seal with proper authority. Recompute eligibility. If suspension promises permanent invalidation, also retire affected tenures. |
| Executor loss | Remove volatile activity. Preserve work and positions. Loss detection alone grants no successor authority. If loss must revoke, require a protected retirement decision. |
| Relocate | Check both paths, descendants, absence of cycles, commitments and joint budgets. Require new effective rights ⊆ old rights for affected subjects unless widening is separately authorized. Preserve restrictions needed after the move. |
| End execution | Retire its tenure. Preserve position and work. Do not erase outstanding obligations. |
| Final removal | Require current management authority and a presently empty dependency set after valid disposition of contents, descendants, grants and effects. Preserve required history and prevent stale name reuse. |
| Recover | Under the recovery extension discover without running the interior, validate one current consistent view, restore sealed and reauthorize activation. Otherwise remain unavailable for new effects. |

Single execution uses one position. Sequential execution changes its tenure. Concurrent execution enables multiple positions under the same guards. Resource sharing varies with scopes and budgets. No role-specific transition is needed.

## 5. What follows mathematically

### A. Selective replacement theorem — paper proof for the reference fragment

Fix two distinct positions p and q of one work identity w. Initially p admits X, q admits Z. Let Y be a distinct eligible successor. Hold independent grants, filters and capacity fixed, with fresh admissible requests and no competing commitments. Let R update p from X to Y, and A(t) append at p using authenticated t.

| Protected order | Result |
|---|---|
| A(X) then R | Contents become C ++ [a]. R preserves them and installs Y. |
| R then A(X) | The equality guard fails. Contents remain C. |
| R then A(Y) | The guard succeeds. Contents become C ++ [a]. |
| R then admissible use at q by Z | L(w,q) remains Z. Its independent eligibility survives. |

**Proof.** Functional update at p reads back Y at p and the old value elsewhere. Append changes contents and any required accounting, leaving L fixed. Substitute these identities into the guards in the indicated order. Thus an old invocation delayed across R cannot cause a fresh append after R. A response delayed after an earlier append has no such effect. Updates to distinct positions commute when their guards are independent. Appends sharing a sequence or capacity need not commute.

For any finite number of replacements the same result follows by induction. At the next replacement only the targeted coordinate changes. A formerly retired tenure remains excluded provided no still-presentable old evidence is allowed to qualify again. Without this premise X → Y → X can admit a delayed first-X request. [Tenure reuse](https://github.com/rock-solid-sites/ASES/blob/c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba/docs/research/kernel-0/Tenure-reuse-and-delayed-admission.md) explains alternatives such as establishing closure before reuse.

**Mechanized components.** [ReplacementIngress.lean](https://github.com/rock-solid-sites/ASES/blob/c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba/docs/research/kernel-0/proofs/ReplacementIngress.lean) covers the two serial orders and erased-origin contradiction for one position. [IndependentContinuity.lean](https://github.com/rock-solid-sites/ASES/blob/c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba/docs/research/kernel-0/proofs/IndependentContinuity.lean) covers Boolean eligibility profiles, selective updates, commutation and encoding bounds. To project the tenure model onto that Boolean model, fix each original tenure t₀(p) and observe whether L(w,p) still equals t₀(p). A replacement clears that bit under the non-reuse premise. This projection forgets which successor is active. It cannot prove successor authentication or the whole lifecycle.

### B. Conditional safety by induction

Take a valid empty initial view. Require a forest of live containment edges, positions belonging to live work, at most one current tenure per exclusive position, feasible resource use, and no abandoned durable dependency. Every effective use must satisfy the current grant and boundary conditions. The last property concerns the decision history.

- Creation introduces a fresh node with a valid path and feasible allocation. A move checks the resulting forest and all affected rights and budgets. Removing a node requires no remaining live references to it.
- Grant and seal changes alter the guards applied to subsequent uses. Dependent rights must be checked transitively against live authority with a grounded source. A cycle of delegations alone supplies no root grant.
- Replacement and retirement preserve work by the update equations above. A fresh append changes only authorized contents and feasible accounting. Volatile loss preserves the durable projection.
- Refusal and historical observation leave the protected view unchanged. Recovery preserves the induction only if the restored view corresponds to an allowed surviving cut and no obsolete alternative can later authorize an incompatible action.

These cases preserve the listed properties by induction on the chosen order. This is a conditional argument at the level of the specified guards. In particular it assumes a correct dependency test, reliable mediation and feasible atomic updates. It supplies neither algorithms for every guard nor a progress proof. A distributed implementation must establish those premises independently.

### C. How much information is necessary?

Let E(h) include **all** trusted distinctions available at decision time, including independent external evidence. If two histories supply the same E and same next input but require disjoint outcomes, no decision function on those inputs satisfies both. Proof by substitution gives one output required to lie in an empty intersection. The argument also applies to a common continuation by induction on its inputs when the future trusted observations coincide.

For n positions suppose every subset of original tenures can independently remain eligible. Require an exact probe of any one original tenure in an otherwise enabled context. Two different subsets differ at some p, so the same probe at p must yield opposite answers. Consequently at least 2ⁿ distinguishable representations are needed across the trusted decision surface, or n bits in a fixed-length binary encoding. The Boolean vector attains this bound **for those probes alone**. For example four profiles for two positions cannot be encoded by one global revoked flag. If only m profiles are reachable and pairwise distinguishable the corresponding bound is ceiling(log₂ m).

This identifies a required distinction without locating the bits in a Kernel table. For a total deterministic interface, equal observations under every future input sequence define a stable equivalence. Quotienting by it suffices because matching all continuations implies matching after each common first input. Distinct classes cannot merge. With state-dependent legal inputs that conclusion can overcount. See [partial contracts](https://github.com/rock-solid-sites/ASES/blob/c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba/docs/research/kernel-0/State-elimination-under-partial-contracts.md). No global bit minimum follows for an unspecified Work Unit interface.

## 6. Stress the model against existing evidence

These are deductions from published histories, not new test runs.

| History | Failure if weakened | Obligation |
|---|---|---|
| X and Y normalize to the same owner request | One decision must both refuse and allow the identical input. | Bind genuine origin before normalization and keep eligibility current through commitment. [Native source](https://github.com/rock-solid-sites/ASES/blob/c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba/docs/research/kernel-0/Where-native-replacement-must-bind-the-execution.md) |
| Resource A definitively refuses X as stale. Then a new X append succeeds at B. | A single handover R would have to occur before the denial and after the later append. | One coherent order across the promised scope. Waiting for both replies is insufficient. [Split owners](https://github.com/rock-solid-sites/ASES/blob/c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba/docs/research/kernel-0/One-handover-across-resource-owners.md) |
| A pending append has no reply when replacement returns. | Completed replies can hide a decision taken too late. | If the prefix must already be fixed, witness commitment or bind the cut in the reply. [Order evidence](https://github.com/rock-solid-sites/ASES/blob/c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba/docs/research/kernel-0/When-handover-order-must-be-fixed.md) |
| T1–T4. Parent permission, competing children, revocation, parent management | Inherited permission, overcommit, stale use or unauthorized administration | Explicit grants, joint feasibility, current path and distinct management check |
| T5, T7–T10. Move to a more permissive parent, premature deletion, split move, mixed recovery, stale emptiness | Silent widening, stranded contents or individually authentic fragments from incompatible cuts | Check transfer and disposition at commitment. Recover one coherent cut. [Move scheduling](https://github.com/rock-solid-sites/ASES/blob/c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba/docs/research/kernel-0/Ordering-policy-preserving-relocations.md) |
| T6. Same authentic image with and without a later revocation | Reopening may restore revoked rights. Refusing both loses availability. | Independent currentness evidence, an assumption excluding rollback, or sealed recovery |
| Native R1 and R2. Exact retry confirms a past effect in both | Treating confirmation as present owner authority fails in R2. | Separate past effect, selected owner settlement and permission for new work. [Recorded matrix](https://github.com/rock-solid-sites/ASES/blob/c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba/docs/research/kernel-0/Native-owner-selection-rollback-result.md) |

### The limit at external effects

In the native studies F3 is the selected owner record and F4 is the effect history. In R1 enough of the reservation survived for retry to repair local settlement. In R2 the selected record predated the reservation. The F4 effect survived once while local settlement remained unresolved. [Comparing both ledgers](https://github.com/rock-solid-sites/ASES/blob/c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba/docs/research/kernel-0/Joining-native-owner-and-effect-evidence.md) can expose that disagreement. It cannot certify all owner-only decisions.

For an outstanding request with no observed effect, absence at one instant does not exclude a late effect. Before terminal cancellation require closure of every old admission path, a protected negative decision and an operation identity that cannot be made fresh by restamping. Otherwise preserve the obligation or stay sealed for conflicting operations. [Eventless retirement](https://github.com/rock-solid-sites/ASES/blob/c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba/docs/research/kernel-0/Qualifying-native-eventless-retirement.md)

If a sink can act after local authorization, distinguish the promise “no new authorization after replacement” from “no subsequent external effect by the old execution.” The stronger promise requires sink-side enforcement or a proven drain before replacement completes. An internal transition cannot make an uncontrolled sink comply.

## 7. Refinement target

A concrete proof needs a relation J(c,s) between concrete configurations and this abstract view. Establish initial correspondence. For every concrete step from a related pair show either an invisible step preserving J with the same s, or matching protected decisions with the same observable results and a related successor. Include failures, late messages, management calls, replies and reads. Show that every protected effect is covered exactly once and respects the promised ordering. Separately prove enabled progress under explicit environmental assumptions. Forward safety simulation alone permits indefinite delay.

## 8. Prior work and a sharper minimum for the fixed owner

**Published research baseline.** The [December completion candidate](https://github.com/rock-solid-sites/ASES/blob/a021c5e2c307d8d0816fbadb12928214d9b16669/docs/research/kernel-0/Proof-target-for-a-guarded-continuing-owner.md) already projects Work Unit, position and temporary execution from a guarded owner. Its selected view separates durable data and obligations, current authority and retained outcomes. The [composition record](https://github.com/rock-solid-sites/ASES/blob/a021c5e2c307d8d0816fbadb12928214d9b16669/docs/research/kernel-0/Guarded-owner-composition-and-native-handover.md) subsequently reports one-step symbolic checks, bounded exploration and native W5/W6 histories. The [integration record](https://github.com/rock-solid-sites/ASES/blob/a021c5e2c307d8d0816fbadb12928214d9b16669/docs/research/kernel-0/Guarded-owner-integrated-acceptance.md) adds W1–W4 custody evidence, an integrated bridge and a second solver. The experimental results from PR #144 are preserved on [main at d53c027](https://github.com/rock-solid-sites/ASES/tree/d53c0275fc81fec689bbca2f381bfa456a332ece/docs/research/kernel-0). The earlier native manager in section 6 illustrates the failure that the fixed-route candidate addresses. Independent operator replay, panel review and adoption are listed as pending in the record.

**Reuse these results.** The earlier [full-view bounds](https://github.com/rock-solid-sites/ASES/blob/c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba/docs/research/kernel-0/substrate-reduction/Retained-information-in-the-bounded-model.md) are 14, 13 and 11 bits in the independent, coupled and exclusive profiles. [Reply-only bounds](https://github.com/rock-solid-sites/ASES/blob/c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba/docs/research/kernel-0/substrate-reduction/Reply-only-information.md) are 12, 13 and 9 bits. Those are different interfaces from the guarded SQLite owner. The draft [joint witness](https://github.com/rock-solid-sites/ASES/blob/a021c5e2c307d8d0816fbadb12928214d9b16669/docs/research/kernel-0/Combining-current-authority-and-historical-results.md) already multiplies independent authority profiles by ordered receipt possibilities. It motivates the count below. Here the historical issuing routes and current route are dependent, and settlement adds a conditional distinction.

### Question and scope

What can we erase from the committed logical state of [owner.py](https://github.com/rock-solid-sites/ASES/blob/a021c5e2c307d8d0816fbadb12928214d9b16669/docs/research/kernel-0/guarded-owner/owner.py) while preserving its exact replies? Consider the initialized owner at completed transaction boundaries with the fixed routes available. Allow every valid call on its assigned channel, including management. Hold the configuration fixed. Exclude in-flight messages, launcher state, fault injection, storage corruption, timing and SQLite internals. Count a deterministic service with no extra history supplied by the caller. This is a source-level deduction for that interface, independent of which traces the fixture happened to run.

### A sufficient encoding

Keep the P route r ∈ {0,1,2}, the ordered list of accepted increment keys at each position, the block lengths giving the P increments issued on each route through r, and an optional claim with its position, key, issuing route and settlement bit.

- The Q route is always 3. Position values equal list lengths. The result of each increment is its one-based index in its own list. Q needs no route labels. P labels are nondecreasing because selection moves strictly forward.
- There is at most one claim, including after settlement. Its result is zero. Its binding already occurs in the receipt relation. No separate duplicate pointer to that receipt is needed. Settlement cannot be inferred from receipt presence.
- Initially the lists are empty and r is zero. An accepted increment extends one list under the current route. Selection extends the route range with empty blocks. Claim installs the unique binding. Settlement flips its bit. All remaining calls preserve this representation. Decoding therefore reproduces every reachable row by induction. A snapshot sorts reconstructed receipts by position and key as in the source.

This removes independent storage obligations for counters, duplicate claim references, and per-receipt ordinal fields. It does not show a practical speedup. A database can usefully cache them.

### Exact distinguishable-state count

Write N for the number of keys per position (10,000 in the source), i and j for the P and Q increment counts, and F(N,k) = N!/(N−k)!. For a final P route r the contribution is

    F(N,i) F(N,j) binom(i+r,r)
      × [1 + 2(N−i)(r+1) + 2(N−j)].

Sum over r = 0,1,2 and i,j = 0,…,N to obtain S(N). The fixed-length information minimum for this committed view is **⌈log₂ S(N)⌉ bits**.

**Counting proof.** Ordered distinct keys give the two falling factorials. Splitting the P list into r+1 consecutive possibly empty route blocks gives the binomial coefficient. Either there is no claim, or a P claim uses one of N−i spare keys and any visited or visitable route through r, or a Q claim uses one of N−j spare keys on its sole route. Each existing claim has two settlement states. Every combination is reachable by visiting P routes in order, issuing each block and any claim at its specified route, and settling if required. Claim timing within that route and P/Q interleaving leave no further visible record. Distinct combinations decode differently. Enumeration gives a matching fixed-length code by rank, ignoring computational cost.

**Small hand check.** With one key per position the contributions summed over routes for (i,j) = (0,0), (1,0), (0,1), (1,1) are 21, 18, 15 and 6. Thus 60 states need six bits. This example changes the key domain for illustration only.

### Removing snapshot saves zero state bits here

Even without snapshot, any two different encodings have a distinguishing legal call.

1. Different receipt maps disagree on a management history query, including absence, issuer, operation or result.
2. With identical receipts but different current P routes, choose the smaller route a and request selection from a to a+1. The replies are selected and conflict. This works even with no unused keys.
3. With identical receipts and routes, the only possible remaining difference is settlement. Settling the matching claim returns settled versus retained.

A distinguishing call may mutate state because its first reply already differs. Thus the lower bound survives snapshot removal. Removing a read API saves information only when the surviving behaviors cannot recover the distinction. In particular a bare unlabelled state graph discards the operational difference between two identical self-loops returning different replies unless that difference is encoded elsewhere.

**Boundary and falsifier.** This argument would fail if a reachable owner view had a decreasing P route in increment order, an unrecorded increment, a reusable settled claim or an inaccessible distinguishing call. Dynamic route reuse, receipt release or a restricted caller language require a new count. A useful next formal obligation is to prove this encoding and its inverse on reachable committed views, then the three separating cases. Existing handover tests need no repetition for that question.

---

Source basis: [ASES main at c249b9d](https://github.com/rock-solid-sites/ASES/tree/c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba/docs/research/kernel-0) and the separately pinned September reduction above. The linked Lean sources were inspected. No proof replay, native run or implementation change was performed. This note is experimental. See [operational minimality](One-conditional-insertion-for-the-fixed-owner.md) for a separate mutation-cost analysis.
