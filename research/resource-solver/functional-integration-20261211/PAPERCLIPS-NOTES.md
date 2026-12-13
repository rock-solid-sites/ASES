---
title: Resource Solver functional integration Paperclips notes
program: ASES
layer: Coordination
document_type: Work Note
status: recorded
authority: Operator-directed candidate
canonical_repository: ASES
---

# Paperclips notes

## Coordinator

- Scope was the existing Dec 11 packet, A1–A11, on a retained candidate branch.
- Preserved the operator limits: no merge, deployment, paid usage or other
  models. No sub-agents or provider routes were used.
- A5–A7 were implemented under the packet's stated symbolic conditions:
  full-view-all-owners, trusted free-only route bindings, a fresh ACK after
  changed entitlements, and no new settlement semantics.
- Rust execution was routed to the public `ubuntu-latest` workflow because the
  workspace has no Cargo toolchain. Python verification ran locally.
- Stopped after the candidate suite passed. Independent review remains
  unperformed, as required by the operator's model limit.

## Builder

- A1 applies the already qualified half-open expiry/TTL and launch-current
  parity changes.
- A2–A4 bind attempt/request/discovery fingerprints into proposals and durable
  launch intent, add the gateway begin/observe surface and scopes, and preserve
  one-use replay/crash behavior.
- A5–A10 add controlled mixed-account admission, trusted route bindings,
  attempt-bound receipt validation, fresh re-acknowledgement, conservative
  unknown usage, unchanged settlement boundary, and composed archive restore.
- A11 adds an optional Unix-socket permit adapter. Falsework records the permit
  outcome before starting the native process and does not retry an uncertain
  start.
- The integrated Rust test found an unbound mixed-account path in direct Store
  admission; it is now rejected during admission and launch revalidation.
- Exact source identities, commands, run IDs, outputs, and local tool limits are
  in `receipts/qualification.md`.

## Auditor

- No separate auditor was dispatched. The operator explicitly prohibited use
  of other models; this note makes no independent-review claim.

## Continuation: role-aware route evaluation

- Continued from candidate `be65d06450939fdd18422dbabec74757e6c68172` after
  verifying that exact HEAD. The original A1–A11 work and note remain intact.
- Added a coordinator-only, project-scoped `evaluate_route` request through
  the existing local controller and Unix-gateway authorization path. The
  evaluator checks exact route identity, fresh qualified evidence, funding,
  entitlement, data policy, family independence, declared fallback, and
  role capabilities for builder, coordinator, reviewer, auditor, and fallback.
- Role suitability and resource reservability are separate outputs. A fresh
  percentage-only included allowance may be role-eligible while explicitly
  `unreservable`; stale or absent allowance evidence is `unknown`. Evaluation
  never authorizes allocation, creates a reservation, or authorizes dispatch.
- Added synthetic Rust integration cases, including a real controller request
  and gateway role/project checks. Public run `49118341946` passed the frozen
  replay and candidate targets (`control` 49, boundary comparison 9, access 3,
  A1–A11 functional 4, and route evaluation 7) at commit
  `168227b330ca64b5f4df1c0dd9b853d4b07e9a89`. The access target exercises the
  operation through a real Unix socket for orchestrator and collector roles.
  Earlier runs `49117366825` and
  `49117647680` exposed compile errors in the evaluator metadata collector and
  fixture timestamp; both failures and fixes are retained in the receipt.
- No live provider route was queried and no live route capacity was inferred.
- No merge, deployment, paid usage, or other-model review occurred.

This document records process notes only. It does not represent a Paperclips
runtime integration, production approval, or release decision.
