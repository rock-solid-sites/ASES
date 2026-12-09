# Functional completion before optimization — operator decision, 2026-12-09

Operator: "Defer the optimization until the module actually works." ASES-39/WNASES-61 primary, ASES-25 performance work deferred for this module. Destination records precede this document. The original specification and three-review adjudication remain authority for acceptance and evidence scope; preserve all existing research and tests. Do not select a universal implementation language/optimizer, tune a threshold or extend synthetic frontier/performance research on the functional critical path.

## Immediate construction target

Source-only inspection of existing Rust reference ba0d97904e35d79aa76fbe9815c98537df1c29c3:
- resource-control/src/bin/resource-gateway.rs handle obtains OS peer UID, opens Store, calls Policy::authorize, then for ordinary operations invokes the controller as a separate process and filters the result.
- resource-control/src/access.rs already has role/account/project grant checks and scoped result filtering, based on a single proposal/job account. It is not the multi-account composed authority model.
- resource-control/src/lib.rs already implements quote, reserve, acknowledge, begin_launch, observe_launch, observe_launch_exit, observe_usage, finalize and reconcile. Use the existing transaction/lifecycle/ledger mechanisms.
- The qualified transaction/scope extensions remain test-only, including all-owner visibility and attempt-bound receipt ingestion. They are not wired to the actual gateway (scope/RESULTS.md). The pre-dispatch gateway check and subprocess operation are distinct boundaries; do not infer that the existing check alone atomically establishes current multi-account authority at mutation time.

Next implement the smallest functional controlled path by reusing these actual surfaces: derive caller from the existing peer boundary, bind exact job/project/account/route/meter scopes to the transaction, enforce applicable current authority at reserve/ACK/launch and scoped reads/receipts, retain one-use intent and uncertain-effect reconciliation, then complete the original five acceptance scenarios with independent acceptance, stop/usage/settlement and archive/recovery. Use a controlled symbolic provider for initial integrated acceptance, followed by an explicitly qualified actual consumer route. Read-only observation integration can proceed separately; Falsework and PJS remain independently usable. No new service, allocator or ledger.

Functional completion is demonstrated operation through the existing interface, not simply green isolated tests or high planner coverage. Keep implementation, qualification and actual route authority distinct. Record material obligation changes in existing Work Issues, reuse discriminating controls, and classify genuine unresolved experiments under adopted ASES-28. Do not perform benchmark work except minimal diagnostic measurement needed to establish functional/resource acceptance. Resume optimization only after the working module and a concrete observed need are established.

This entry records an operator-approved priority and source inspection, not a new implementation, experiment, production selection, release or claim that the gateway is currently qualified.
