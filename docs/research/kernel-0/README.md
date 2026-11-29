# Kernel-0 research

**Current requirements input:** [Kernel-0 Evidence Packet](Kernel-0-Evidence-Packet.md). This is the deliberately neutral requirements/adequacy packet, not a complete Kernel ontology, primitive vocabulary or implementation. Its contents remain unchanged during the November documentation reconciliation.

For current architectural intent and non-goals, see the [Execution Engine Vision](../../architecture/Execution%20Engine%20Vision.md). For implementation history, November experimental PRs, remaining Work Unit adequacy tests and original rejected designs, see the [Engine Architecture and Experiment History](../../historical/Engine%20Architecture%20and%20Experiment%20History.md).

The [September reasoning-session decision record](Kernel-0-Reasoning-Session-Decision-Record.md) explains the historical open-derivation protocol; it is not a current launch assignment. Preserve clean-room separation for new open derivations: do not include candidate designs, reviewer conclusions or historical implementation paths unless necessary to the requested task. Actual dispatch requires the current task-relevant skills and authorization, not September model/host assumptions.

## Experimental findings

The owner experiments give executable witnesses for local handover, content continuity and reply-level isolation. The distributed protocols give conditional proofs about gates, voters and holders. The containment studies identify family-wide counterexamples to inferring authority from structurally valid trees. None selects an engine implementation. The relevant result depends on what the consumer can observe and which restrictions must survive loss.

### One handover and its recovery

- [When does a Work Unit need independently recoverable executor positions?](Independently-replaceable-work-unit-positions.md) derives the authority distinctions needed for selective replacement and an unaffected-position control.
- [Tenure reuse and delayed admission](Tenure-reuse-and-delayed-admission.md) gives a conditional lower bound on safe identifier reuse, a bounded schedule experiment, and the resulting Work Unit owner verification obligation.
- [One handover across resource owners](One-handover-across-resource-owners.md) derives a two-resource witness for a failed Work Unit handover and checks a conditional construction for repeated replacements over a fixed set of resources.
- [When do independent Work Unit histories admit one coherent cut order?](Checking-coherent-cuts-across-independent-positions.md) gives an exact graph check for version intervals and a hardness boundary for joint observations.
- [How hard is it to check a history without the replacement order?](Checking-handover-when-replacement-order-is-unknown.md) gives a graph check with exact observations and NP-completeness with two candidates per probe.
- [Checking a history across repeated handovers](Repeated-handover-histories.md) gives a complete decision procedure for an ordered succession with known local orders, and a lower bound on the number of observations needed to explain some failures.
- [When can ordering between Work Unit effects be removed?](Removing-order-between-work-unit-effects.md) checks local swap sufficiency across reachable prefixes and the failure of pair tests against a shared cap.
- [When can split authorities publish a handover separately?](When-split-authorities-can-publish-separately.md) derives exactly which observation surfaces must switch together under a one-replacement contract.
- [How strongly can a future challenge distinguish a committed prefix?](Quantifying-a-prefix-commitment-check.md) gives sharp baselines for a width-limited early choice and later challenge.
- [How many history witnesses must an online verifier keep?](How-many-history-witnesses-must-a-verifier-keep.md) gives the cut trade-off between trusted evidence and retained legal explanations.
- [When must Work Unit handover order be fixed?](When-handover-order-must-be-fixed.md) separates ordinary history checking from a witnessed, prefix-preserving cut and gives a late-decision counterexample.
- [Which gates must fence a handover?](Which-gates-must-fence.md) gives a certificate for barriers on partially completed writes, a selection complexity bound, and controls for cached approvals.
- [Changing the set of resource owners at handover](Changing-the-set-of-resource-owners.md) extends the arbitrary-member proof to joins and removals, including delayed activation at an owner that never opened.
- [Aborting a handover without reviving obsolete votes](Abortable-handover-and-catch-up.md) proves abort and direct catch-up first for fixed membership, then for a changing voter set, including a counterexample to simply conjoining the two prior invariants.
- [When can separate leases authorize the same effect?](Finding-a-common-lease-window.md) derives exact joint commit windows and distinguishes real overlap from a safe common timestamp.
- [When can a lease replace a Work Unit admission fence?](When-a-lease-can-replace-a-fence.md) derives tight clock-evidence thresholds and distinguishes expiry of admission from custody and charge release.
- [Which resource owners must a recovered selector fence?](Fencing-after-membership-rollback.md) proves an observation limit under rollback and gives an admission-closure alternative to exact membership recovery.
- [When is an earlier gate snapshot safe to resume?](Recovering-a-gate-with-votes-in-flight.md) derives an exact recovery threshold for one genuine gate rollback with old summaries and escaped votes still deliverable.

### Accepted contents, retries and observations

- [When can a fence also prove that an old approval never issued?](When-a-fence-attests-that-authority-never-issued.md) distinguishes future closure from enough durable evidence of no past approval.
- [Can safe terminal votes still leave an attempt unsettled?](When-acceptance-and-cancellation-votes-can-stall.md) gives exact safe threshold and competing-vote stall conditions.
- [Which quorums can recover a selected owner cut?](Which-quorums-can-recover-owner-selection.md) gives exact certificate-retrieval thresholds and the direct-read boundary across membership changes.
- [Which cancellation outcomes can recovery infer from a closed epoch?](Recovering-cancellation-without-retaining-every-attempt.md) derives which eventless histories a terminal response must distinguish.
- [What can recovery repair without learning an external outcome?](Recovering-an-external-effect-without-an-outcome.md) separates blind convergence of external state from exact historical outcome recovery.
- [What evidence can restore current owner selection?](Recoverable-owner-selection.md) derives a protected selection construction and the conditions under which an eventless reservation could instead be cancelled.
- [What can native recovery restore from surviving history?](Restoring-history-without-restoring-authority.md) uses the actual owner write order to separate monotone historical evidence from selected pending obligations and current authority.
- [Native owner selection rollback](Native-owner-selection-rollback-result.md) exercises three genuine F3 selection cuts and demonstrates F4 historical success with unresolved owner settlement.
- [What must a rejection witness say about concurrent repair?](Verifying-the-effects-attributed-to-a-rejection.md) proves that matching state and reply traces can hide different settlement authority.
- [Can a rejected retry settle an older effect?](Can-a-rejected-retry-settle-an-old-effect.md) identifies a source-level owner mutation conditional on old evidence even when the sink rejects the new submission.
- [What does the native owner actually acknowledge?](Native-acceptance-and-recovery-boundaries.md) maps the protected-witness question onto the pinned native source and identifies where exact retry, F3 currentness and W5/W6 diverge.

- [A local owner witness for activation, replacement and replay](Local-owner-admission-and-replay.md) exercises W5/W6-shaped local histories at process-loss cuts on either side of the actual append commit.
- [What a receipt reveals across Work Unit scopes](What-a-receipt-reveals.md) tests reply-level isolation in the local owner and checks scope-relative receipts across the same crash windows.
- [What must survive replacement to answer an old retry?](Receipt-retention-after-replacement.md) counts distinguishable histories with identical application bytes and verifies conditional reclamation under a prefix-release contract.
- [What must remain recoverable when an old admission path is closed?](Custody-at-an-admission-closed-cut.md) derives final-extent binding and an availability criterion that keeps fences and custody proofs independent.
- [Which retained Work Unit views leak when combined?](Private-custody-across-changing-observers.md) gives exact linear secrecy and recovery checks across pooled observations and an epoch-mask counterexample.
- [When can private Work Unit contents survive holder loss?](When-private-work-can-survive-holder-loss.md) characterizes compatible recovery and privacy coalitions and gives a sharp threshold with missing and undetected faulty shares.
- [What evidence shows that accepted contents survive handover?](Surviving-content-at-handover.md) separates version and storage custody from a checkable recovery certificate, and derives exact domain-loss bounds for linear contents.
- [Transferring the accepted prefix between local resource owners](Transferring-the-accepted-prefix.md) exercises ten process-loss cuts in a three-database handover, including recovery after the outgoing store becomes unavailable.
- [Where can a Work Unit acknowledge an append that must survive rollback?](Committing-to-a-surviving-cut.md) tests protected decision ordering, exact retry and separate surviving custody under process loss and owner-image restore.
- [Which holders may release immutable Work Unit contents after a handover?](Retaining-immutable-content-across-attempts.md) proves a repeated storage-promise protocol and produces complete data-loss histories for two weakened receipt or release rules.

### Nested Work Units and managerial authority

- [Can separate policy owners verify grounded authority through a shared interface?](Composing-authority-through-module-summaries.md) proves exact least-closure composition from local summaries.
- [When can authorization proofs be combined if they spend a right?](Combining-proofs-that-spend-authority.md) distinguishes reusable grant derivation from disjoint consumption at one coherent cut.
- [When does delegated authority remain grounded after withdrawal?](Grounding-delegated-authority.md) gives a circular-support counterexample, an exact local recomputation proof and a structural alternative using prior incarnations.

- [How much can role scopes compress independently withdrawable authority?](Role-compression-under-selective-withdrawal.md) gives exact role requirements for one withdrawal and for repeated selective withdrawal.
- [When can Work Unit containment express managerial authority?](Authority-without-containment.md) characterizes single-subtree scope policies, bounds the cost of using multiple subtrees, and checks a direct policy with independent cross-cutting vetoes.
- [Which withdrawals must still work after a Work Unit moves?](Reparenting-and-surviving-withdrawals.md) distinguishes point-in-time scope from retained withdrawal power and derives the greatest safe policy under partial visibility.
- [When can sealed Work Units change parents independently?](Concurrent-moves-of-sealed-Work-Units.md) gives an exact compressed check for every mixture of parent edits and a constructive safe serial schedule when the target containment tree is valid.
- [What authority becomes visible during a batch of Work Unit moves?](Authority-in-mixed-containment-trees.md) checks every possible containment path and proves that an arbitrarily large set of moves can require one observable publication even when all intermediate structures are trees.
- [How hard is it to find a safe order for Work Unit moves?](Ordering-policy-preserving-relocations.md) proves NP-completeness with fixed containment filters, and gives a greedy algorithm with a deadlock certificate for a tractable subclass.
- [How much independent seal state must a Work Unit retain?](How-much-seal-state-survives.md) derives the exact future-observable quotient of independently asserted and jointly releasable vetoes, including a counterexample under authority reconfiguration.
- [Which changes of managerial authority preserve a compact seal record?](Seal-state-under-policy-evolution.md) gives an exact migration test, a cross-policy counterexample and a complexity result for permitted upgrade paths.

### Decision cost and trusted evidence

- [When do separate owner proofs establish one recovered cut?](Grounding-modular-assurance-after-recovery.md) verifies an inductive dependency rule and distinguishes authentic images from coherent predecessor cuts.
- [Which verification observations distinguish the remaining explanations?](Selecting-discriminating-verification.md) derives how to select verification probes and checks where joint evidence is essential.
- [Can a single protected switch preserve independent approval?](One-protected-switch-with-separate-approval.md) distinguishes a fixed guarded selection from unrestricted replacement and general transactions.
- [When do separate checks prove one legal effect?](When-separate-checks-prove-one-legal-effect.md) verifies when independently observed checks can jointly enforce a guarded effect while preserving required positive cases.
- [What makes authority checks independent under a common fault model?](How-independent-are-authority-checks.md) derives an exact effect-specific failure support test and separates real redundancy from shared premises.

- [When is a state partition too strong for Kernel-0 minimization?](State-elimination-under-partial-contracts.md) contrasts exact total-interface quotients with overlapping closed covers and gives a strict three-state counterexample.

- [What changes when three usage reports may overlap?](Reconciling-three-or-more-usage-sources.md) proves the exact aggregate interval and a record-level hardness boundary for three sources.
- [How much usage can partly overlapping reports establish?](Reconciling-partly-overlapping-usage-evidence.md) derives exact union bounds for two qualified sources and a counterexample for indivisible charges.
- [What capacity must a Work Unit hold for unresolved external attempts?](Budgeting-for-unresolved-external-attempts.md) derives exact and conservative exposure bounds from enforceable downstream outcome constraints.
- [Which resource reservations can be honored after a domain loss?](Backing-resource-promises-after-domain-loss.md) gives exact resilient matching conditions for slot loss and correlated outages.
- [Can early resource bindings leave room for every promised future?](Binding-early-reservations-for-several-futures.md) derives the common binding condition and a hardness boundary with two future alternatives.
- [When must a reservation name its physical backing?](When-reservations-need-specific-resource-backing.md) gives separate matching criteria for joint feasibility and arbitrary local materialization.
- [What identity must survive whole-resource retyping?](When-whole-resource-retyping-needs-a-new-identity.md) proves a lineage reduction and the non-revival requirement even when the same kind returns.
- [When do authorized resource conversions conserve capacity?](Conservation-under-authorized-resource-conversion.md) gives an exact dual certificate for a positive conserved measure or a productive mixture of rules.
- [When can a transferred Work Unit allowance be reclaimed?](Transferring-and-reclaiming-resource-allowances.md) gives a conservation proof, a lost-acknowledgment limit and a rollback obligation for dynamic rights transfer.
- [Which capacity promises can disconnected Work Units honor together?](Disconnected-resource-allowances.md) derives an exact check for fixed independent allowances under shared linear budgets and identifies a limit on definitive global denials.
- [Can one private allowance be optimal for every resource bundle?](Private-admission-for-several-resource-rows.md) gives sharp single-bundle graph bounds and an incompatible pair of vector release laws.
- [How much success can safe randomized admission promise privately?](Safe-randomized-admission-with-private-headroom.md) derives and attains exact scalar success bounds for a backed private release.
- [How much shared headroom can a Work Unit keep private?](Privacy-and-shared-capacity.md) proves a reply-level conflict between exact pooled admission and concealment, and characterizes the minimum disclosure for bounded underuse.
- [When can authority be checked without a common snapshot?](When-authority-can-be-checked-without-a-snapshot.md) gives exact one-sided decision bounds and minimum per-decision certificates for monotone guards.
- [Which observations must be revalidated at commitment?](Minimum-revalidation-at-commit.md) derives sufficient commit-time observations from possible interference, with decision-table checks for the local owner and an adaptive-read lower bound.
- [Which state reductions preserve a Work Unit progress proof?](Removing-state-while-preserving-progress.md) verifies infinite path lifting and a spurious stall under a forward-only reduction.
- [When does a shared scheduler preserve each owner’s progress promise?](Composing-owner-progress-under-shared-scheduling.md) verifies how to carry global fairness to local obligations and gives two starvation witnesses.
- [When can a Work Unit promise bounded recovery?](When-recovery-can-promise-a-bound.md) distinguishes finite-trace bounds from qualitative fairness and gives a ranking certificate.
- [When does a recovery implementation have to make progress?](When-recovery-must-make-progress.md) gives an exact finite-state progress test under declared fairness and checks when the promise would be vacuous.
- [When does a safe recovery choice preserve future progress?](Recovery-as-repeated-decisions.md) gives an exact repeated-decision criterion and a counterexample to reusing one-shot safety.
- [How much recovery evidence is needed when several outcomes are legal?](Recovery-with-several-legal-outcomes.md) extends exact-answer coloring to alternative outcomes and states when pairwise checks remain complete.
- [How much currentness evidence must survive a Work Unit rollback?](How-much-currentness-must-survive.md) gives matching stamp encodings and lower bounds for whole, per-owner and block recovery with authentic ancestral candidates.
- [Can a progress stamp reconstruct which prepared Work Unit updates committed?](Reconstructing-a-cut-from-prepared-updates.md) counts indistinguishable committed cuts under partial order and exhibits two different acknowledgments with identical recovered SQLite files.
- [Can an online owner maintain the minimum recovery stamp?](Maintaining-a-recovery-stamp-online.md) proves that replayable cumulative updates can force full version-vector state behind a much smaller validation result.

## Verification and open boundary

A fresh checkout of public main at 54ad041 replayed all 24 Python research scripts in this directory, including the two preceding studies. All exited successfully. A subsequent clean-checkout replay also passed the 25th script, which checks the online stamp lower bound against all common update suffixes in the bounded state graph. [Online replay source](https://github.com/rock-solid-sites/ASES/tree/1ca52e1385bd86bf250ba6d3b7f3245c112bda82/docs/research/kernel-0)

Z3 4.13.3 and cvc5 1.4.2 each returned the expected answers on all six SMT-LIB files: 31 unsatisfiable positive obligations and 12 satisfiable controls. This was a repeat execution on the same host, not independent model authorship or engine conformance testing. Exact commands and bounded coverage are in the individual studies. [Replayed source](https://github.com/rock-solid-sites/ASES/tree/54ad0418803eae03019031005c3447fca9963f7e/docs/research/kernel-0)

The strongest local content witness uses three separate SQLite stores and ten interruption points. General distributed conformance still requires a real owner to authenticate issuing scopes, enumerate every writable and destructive alias, and preserve both authority and accepted material under its declared failure model. The online maintenance result identifies when repeatable notifications force the full version vector to survive behind a compact validation result. An implementation must still establish how acknowledged publications and the trusted updater agree across process or storage failure.

## Foundational research checkpoint, 2026-11-28

These results are experimental research from the public main baseline [f443e20](https://github.com/rock-solid-sites/ASES/tree/f443e20640c8a458da244fcc590f0fd0733126df/docs/research/kernel-0). They evaluate separate clauses of proposed Kernel and Work Unit contracts.

| Demonstrated within its stated model | Load-bearing condition |
| --- | --- |
| Exact pooled admission distinguishes frozen headroom. A bounded-underuse disclosure has a tight minimum alphabet. | Observe terminal outcomes and support the declared request amounts. The conservative alternative must back its public allowance. |
| An implementation can pass every completed handover history check while deciding old acceptance after the replacement reply. | The completed-history interface hides the decisive event. A complete effect-bound witness or a replacement reply binding the accepted cut changes what can be verified. |
| Fresh numbering and the resumed selector's local view do not give outgoing-member availability. A census or old-enable closure certificate supports a different recovery contract. | Every independent old admission path is accounted for. The effect-closure alternative assumes participation and custody are addressed separately. |
| A protected adoption decision preceded by surviving staging preserves exact retry and committed bytes in the rollback fixture. | The protected decision and selected bytes actually survive the modeled loss. All authoritative replies and reads derive from that decision. |
| One tree node per managerial scope expresses exactly laminar extents. A direct scope relation supports crossing extents in the local Work Unit fixture. | Stable unique resource identities and independent veto semantics. The single-subtree restriction is an architectural choice. |

The triad is a candidate way to describe these duties. The examples give no argument that a triad, a separate native attachment object, or containment-derived authority is required. They also give no full sufficiency proof for the existing primitives. Test authority at the effect boundary, visibility across observers, and continuity across the declared failure projection. The same status label or named transition can satisfy one of these contracts and fail another.

**Clean-checkout replay.** From git tree `8f36011c2abf48431587011ab9440cff88a91331`, Python 3.12.14 ran all 32 research scripts, including the five new ones. The earlier fixed-membership rollback also passed its separate two-gate/two-attempt run. Z3 4.13.3 and the cvc5 1.4.2 wheel (library version `1.4.2-modified`) agreed on all seven unchanged SMT-LIB files: 36 expected unsatisfiable obligations and 14 expected satisfiable controls per solver. The documentation audit passed 20 unit checks and classified all five new reports Experimental / Derived without warnings. These checks replay the models and fixtures. They establish neither native-owner correspondence nor physical durability.

**Research frontier.** The protected decision and the staged reference are the next conformance seam. For a pinned native owner, identify the real authoritative append, replacement, first consequential observation and recovery decision. Check the two orders around replacement plus loss after durable acceptance and before any reply. Verify exact bytes, the stable old receipt, and rejection of a fresh old request against the owner's own effects. If any relevant effect lies outside the protected decision, first establish what authoritative evidence can survive. The distributed continuation asks whether an issuance certificate is complete across crash and publication, and whether the same gate may be omitted from admission fencing while remaining necessary for custody. The architectural continuation compares a tree-based candidate with direct scoped authority on the same public histories, including crossing scopes where they are required.

**Procedure provenance.** The research started under public workflow-orchestration v1.0.9. Its v1.0.10 and the experiment-admission procedure appeared on main during the run and were retrieved during consolidation. These local milestones have git checkpoints and retrospective evidence. No prospective revision-bound admission under the newly published procedure is claimed. Use its [current decision and experiment procedure](../../methodology/ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md#experiment-and-decision-admission) for the next separate experiment.

## Native recovery continuation, 2026-11-28

The continuation began at [the previous main checkpoint](https://github.com/rock-solid-sites/ASES/tree/1fcaa75d7d05541027d62ead6d6c752209aa9705/docs/research/kernel-0) under workflow-orchestration v1.0.10 and the task-scoped method v1.1.9. The next native investigation used one operator-admitted frozen matrix bound to its SHA-256 in WNASES-36. Source inspection, deductive analysis and archived-evidence verification advanced independently of that admission. The existing native implementation stayed pinned throughout.

- **Observed.** Three native cases retained exact F4 historical acceptance and one journal event. R1 restored the selected local owner settlement. R2 preserved F4 success while owner settlement remained unresolved even though the original owner record file survived. Rechecking the archived native UID capture passed both original histories and both negative controls. [Native matrix](Native-owner-selection-rollback-result.md) · [Archived evidence crosswalk](Native-acceptance-and-recovery-boundaries.md)
- **Derived.** A fence and a valid earlier content receipt can miss a last old append. The final extent must be bound to the actual admission closure. For a contract promising one replacement across multiple current-state read surfaces, the permitted read orders likewise determine the exact atomic publication groups. [Final-extent argument](Custody-at-an-admission-closed-cut.md) · [Publication groups](When-split-authorities-can-publish-separately.md)
- **Derived, pending design decision.** Immutable owner records written before pointer selection can survive whether or not they were selected. A surviving published F4 cut supports historical observation and can omit F3-only decisions. Keep outcome repair observation-only unless surviving authority and complete obligations also justify new actions. [Historical versus prospective authority](Restoring-history-without-restoring-authority.md)

The strongest next design discriminator is what independent evidence would let the native owner re-establish **current** selection and outstanding effects after losing its selected pointer. A historical replay probe cannot settle that question. A bridge should specify the observer's entitlement to owner settlement, the authority recovery cut and the scope of any atomic publication before testing placement. The W5/W6 runtime remains blocked on an owner-authenticated X→Y interface. Multi-owner final-extent and custody composition remains a conditional argument awaiting implementation correspondence. The admitted matrix is settled. Any distinct future runtime matrix follows the current admission procedure.

## Autonomous foundations continuation, 2026-11-28

This continuation used public baseline [97a3ddc9](https://github.com/rock-solid-sites/ASES/tree/97a3ddc905b85cf57c179a170b0bf508e131fa51/docs/research/kernel-0) and the current experiment-admission procedure. Published studies on authority, effect order, progress, runtime assumptions and resource accounting expand the research frontier without selecting a primitive set or adopting an implementation.

| Evidence and decision status | Result or continuation |
| --- | --- |
| **Mechanically checked in the abstract model** | Independent guard observations can all agree with required successes and still accept a prohibited joint effect. Selective replacement distinguishes as many recoverable authority states as reachable old-bearer eligibility profiles. A forward-only state reduction can introduce a false infinite stall. [Guard factorization](When-separate-checks-prove-one-legal-effect.md) · [Independent positions](Independently-replaceable-work-unit-positions.md) · [Fair path lifting](Removing-state-while-preserving-progress.md) |
| **Deductive and conditional on the selected effect and loss profiles** | Surviving selection evidence and authorized retirement of an eventless reservation solve different owner obligations. Independent approval can fit a single guarded selector when all effective observations follow it. A productive combination of legal resource conversions refutes a positive linear conservation certificate. [Owner recovery](Recoverable-owner-selection.md) · [Protected switch](One-protected-switch-with-separate-approval.md) · [Conversion proof](Conservation-under-authorized-resource-conversion.md) |
| **Prior native observation retained** | The earlier, separately admitted R0–R2 experiment supplies the distinction between F4 historical success and F3 current settlement. It remains source-pinned with no new runtime evidence in this continuation. [Native result](Native-owner-selection-rollback-result.md) |
| **Outstanding design decisions** | Select the eventless-reservation contract and define which F3/F4 status observations belong to the same authoritative operation. Specify the exact independent replacement and scheduling obligations before treating an executor position as necessary kernel state. W5/W6 still needs a native owner-authenticated X→Y interface, then a separately admitted effect-bound experiment. |

The new Lean files are standalone and were checked with Lean 4.19.0. Their documents state exactly which obligations were mechanized. The remaining constructions and impossibility arguments use explicit assumptions and conditional proof premises. Neither check establishes physical custody, actual external settlement, general scheduler conformance or a production authority boundary.

**Resume at the least expensive remaining discriminator.** For currentness, map exact restoration and protected cancellation to the same eventless reservation cut. State the allowed terminal outcome, late-effect exclusion, retained old evidence and required positive fresh action before qualifying any run. For primitive comparison, bind the selected version of the historical definitions and distinguish operative semantics from exploratory labels. For W5/W6, identify the first genuine owner-side effect gate and test old-before, old-after and new-after the same authenticated replacement. If that seam is unavailable, continue with source and proof comparisons. [Verification probe selection](Selecting-discriminating-verification.md) · [Required progress](When-recovery-must-make-progress.md) · [Current experiment admission](../../methodology/ASES%20Task-Scoped%20Information%20and%20Handoff%20Method.md#experiment-and-decision-admission)
