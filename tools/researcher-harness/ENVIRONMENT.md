---
title: Researcher Harness — Environment and Qualification
version: 0.1.0
program: ASES
layer: Implementation
document_type: Guide
status: Experimental
authority: Derived
canonical_repository: ases
depends_on:
  - tools/researcher-harness/PROJECT.md
related_documents:
  - tools/researcher-harness/VERIFICATION.md
last_updated: 2026-11-30
---

# Environment and qualification

## Pinned baseline

Lean 4.19.0 is the version used by the existing substrate proofs. Do not silently switch to another version. The ordinary tools are upstream CLIs, not project-specific reimplementations.

On an authorized Debian worker, if absent, install Lean via the upstream [elan installer instructions](https://lean-lang.org/install/) and select the exact toolchain using:

```sh
elan toolchain install leanprover/lean4:v4.19.0
elan which --toolchain leanprover/lean4:v4.19.0 lean
```

Use the selected actual executable directory on PATH for the harness. If the installed elan version does not support the second command's option, resolve the pinned path using its documented toolchain-selection mechanism and verify its version. Do not change another project's default toolchain. Install z3 and cvc5 from an approved package source on the selected worker (Debian: packages `z3` and `cvc5`), then record their actual versions; exact SMT versions are not yet established for this harness. Do not install on the shared orchestration host without assessing isolation, credentials and headroom. An actual install is not claimed by this recipe.

## Qualification checklist

1. Inventory in the actual intended researcher environment. Verify executable path, version and known fixture. Make only qualified operations available.
2. Existing Lean source: use the exact public revision `12d010eab53142550415a097fbe63cef17178ea4` and file `docs/research/kernel-0/substrate-reduction/proofs/BoundedState.lean` (blob `8222ae04296e539174bb462d3876e637eb7c804d`). The source prints named axioms for two theorems and includes decidable arithmetic examples. Confirm original input hash, actual toolchain, expected named declaration outputs and diagnostics. This is a known replay, not new research.
3. SMT fixture: `fixtures/contradiction.smt2` expects exactly unsat; `fixtures/witness.smt2` expects sat plus a witness satisfying x = 7. Verify both, distinguish unknown/error. Record real version, input and output.
4. Proof delegation needs stronger checking than the wrapper. Freeze definitions/imports, theorem type and permitted axioms; prove only the designated body; independently compare exact statement and actual transitive axioms. Reject changed valid theorem, sorry/admit, unexpected imports, missing target, unapproved axiom and vacuous exit-zero. The native newer Lake comparator/check is a candidate after independent version qualification; not part of 4.19 baseline.
5. Execute model-generated code only under a separately qualified isolated executor without credentials or publication privileges. The local wrapper is not that executor.
6. Keep real verification output and negative controls with the owning artifacts. Record unknowns instead of interpreting a missing result as absence.

## Existing host status

The 2026-11-28 VPS bootstrap inventory reported Codex, OpenCode, Git, Node, Tailscale and Modal, but did not list Lean, Z3 or cvc5. No actual installation or fresh host test is claimed. Sol's earlier substrate session reported Lean 4.19.0 checked 23 proof files. Fresh session availability must be established. Actual frontier-to-controller access, current approved worker route, authentication and quota are unresolved; no arbitrary Work Notes message authorizes execution.
