---
title: Resource Solver functional integration candidate
program: ASES
layer: Implementation
document_type: Candidate Record
status: in_progress
authority: Operator-directed candidate
canonical_repository: ASES
---

# Resource Solver functional integration candidate

This candidate implements the bounded A1–A11 slice in the adjacent packet. It
is retained on a task branch and is not merged, deployed, or treated as
production authority.

## Source identity

- ASES main base: `c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba`.
- Rust source: `resource-control/` imported without changes from
  `experiment/property-real-resource-control-20261119` at
  `ba0d97904e35d79aa76fbe9815c98537df1c29c3`.
- Governing packet: `../PACKET.md` from ASES main.
- Candidate branch: `codex/resource-solver-functional-integration-a1-a11-20261213`.

## Scope and evidence

The only runtime effects exercised by this candidate are deterministic local
tests with synthetic A/B/C accounts and a fake native adapter. Provider calls,
paid usage, model inference, production promotion, and cross-database
atomicity are out of scope. Verification receipts and Paperclips process notes
will be recorded under this packet directory as they become available.

This record identifies the source baseline only. A1–A11 are not yet verified.
