---
title: Resource Solver functional integration candidate
program: ASES
layer: Implementation
document_type: Candidate Record
status: candidate_verified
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
are retained under this packet directory.

Implementation and deterministic verification for A1–A11 are complete on the
candidate branch. The candidate remains unmerged and is not production
authority. Independent review was not run because the operator prohibited
other models. See `receipts/qualification.md` for exact commands, runner IDs,
outputs and limits, and `PAPERCLIPS-NOTES.md` for coordinator/builder notes.

## Verification identity

- Rust candidate source verified at `5cfbf2b4d5a91782109df2565b83fcf24814773c`.
- Public GitHub Actions run `49108678108` passed the frozen A1 replay and all
  four current candidate test targets: `control` (49),
  `launch_boundary_compare` (9), `access` (3), and
  `resource_solver_functional` (4).
- Falsework adapter branch `codex/resource-solver-permit-adapter-a11-20261213`
  passed 307 local Python tests at `3fb2528f97ca596f5f19008c7906f49c0df8d78d`.
- The Rust toolchain is unavailable in this workspace; Rust execution used the
  public `ubuntu-latest` runner. The workflow generates and hashes the lockfile
  in CI before the current candidate tests.
