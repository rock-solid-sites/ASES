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

## Latest instrument qualification — 2026-11-30

The Chat container's native Z3 **library** 4.13.3.0 was verified by replaying the original two Kernel-0 SMT-LIB files at 12d010eab53142550415a097fbe63cef17178ea4 and both existing harness fixtures. All 18 status results matched. Independent arithmetic checks of all four research SAT witnesses passed; malformed-input and resource-exhaustion controls returned failure. Exact inputs, library identity, outputs, control scope and limitations are in [VERIFICATION.md](VERIFICATION.md#native-instrument-qualification--2026-11-30). The diagnostic scripts in qualification/ use the upstream native shared library, not a simulated solver.

For an authorized disposable Debian amd64 workspace with the observed native library and trusted inputs already available:

```sh
# From the ASES checkout, choose a NEW scratch directory and copy the
# exact pinned originals into it; keep the public research files unchanged.
REPO="$PWD"
SCRATCH=$(mktemp -d)
# Verify these files against the pinned Git blobs in VERIFICATION.md.
cp docs/research/kernel-0/abortable_induction.smt2 "$SCRATCH/"
cp docs/research/kernel-0/abortable_membership.smt2 "$SCRATCH/"
cp tools/researcher-harness/fixtures/{contradiction,witness}.smt2 "$SCRATCH/"
cd "$SCRATCH"
for f in abortable_induction.smt2 abortable_membership.smt2 contradiction.smt2 witness.smt2; do
  timeout 15s python3 "$REPO/tools/researcher-harness/qualification/z3_replay.py" "$f" > "$f.stdout" 2> "$f.stderr" || exit 1
done
```

Review complete stdout and stderr against the recorded expected results; exit zero alone is not a semantic result. To reproduce the four witness checks, create disposable copies of the two research inputs, inserting get-value with variables d c p t h v r b (induction) and d c m n p t h v u r b named (membership) after the seventh and eighth check-sat commands, before each pop. Name the copies abortable_induction-witness-control.smt2 and abortable_membership-witness-control.smt2. Run the same driver to the corresponding .stdout files and execute qualification/verify_witnesses.py from the scratch directory with Python assertions enabled. The verifier is specific to those exact cases and is not a general SMT certificate checker. No execution of untrusted inputs or unattended worker qualification follows.

Current state:
- **Z3 native library:** qualified only for the reproduced inputs and tested controls in this exact local environment.
- **Z3 executable/harness wrapper:** unavailable; wrapper correctly refused missing executable.
- **Lean 4.19.0, statement preservation, transitive axiom checking:** blocked pending real toolchain and comparator qualification.
- **cvc5:** blocked pending executable/dependencies; independent solver cross-check remains open.
- **Actual intended researcher environment:** not qualified by a local Chat replay.

Package and official binary download attempts did not supply the missing tools in Chat. GitHub repository access is not the issue. Use the existing authorized provisioned execution host or approved package transfer for remaining tests; do not assume available quota or silently change tool versions. The wrapper's inventory and receipts retain their original semantics.

## Public Actions route — qualified 2026-11-30

The operator selected standard public GitHub Actions runners for native instruments, not the temporary Chat container. [Successful run 46360467394](https://github.com/rock-solid-sites/ASES/actions/runs/46360467394) installed Lean 4.19.0, Z3 4.8.12 and cvc5 1.1.2 and replayed the exact original research sources. Both jobs and all listed controls passed. The cvc5 adapter now explicitly enables incremental mode. See [verification](VERIFICATION.md#public-github-actions-instrument-qualification--2026-11-30) for exact scope, failed first run and recovery, tool versions and limits. The earlier local inventory is historical, not a remaining blocker to these Actions replays.

[Workflow](../../.github/workflows/researcher-harness-qualification.yml) runs on relevant workflow/wrapper changes to main or manual dispatch. Read-only repository access, no secrets, standard hosted runner; existing pinned cases only. This qualifies the bounded native replay and named axiom controls, not arbitrary candidate proof acceptance or an authenticated researcher-visible operation interface. Actual caller request/result qualification is still open.
