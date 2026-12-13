---
title: Resource Solver functional integration qualification receipts
program: ASES
layer: Implementation
document_type: Verification Receipt
status: candidate_verified
authority: Operator-directed candidate
canonical_repository: ASES
---

# Qualification receipts

Packet: `../PACKET.md` (SHA-256 `e6e04426edbdc20d57fcdd3e6337936cc2473e02`).
Rust candidate branch: `codex/resource-solver-functional-integration-a1-a11-20261213`.
Rust code tested at `5cfbf2b4d5a91782109df2565b83fcf24814773c`, based on ASES
main `c249b9daf54664c7feb03c2e4fa7de6e0ecd01ba` and resource-control pin
`ba0d97904e35d79aa76fbe9815c98537df1c29c3`.

## Workspace write qualification

Executed in `/workspace/ASES`. No permissions were changed and the only write
was the unique temporary file shown below. The file was removed; before and
after `git status --short` were empty (exit 0).

```text
$ git status --short
[no output]
exit=0

$ git rev-parse HEAD
5cfbf2b4d5a91782109df2565b83fcf24814773c
exit=0

$ findmnt -no TARGET -T "$PWD"
/workspace
exit=0

$ findmnt -no OPTIONS -T "$PWD" | cut -d, -f1
rw
exit=0

$ scratch_file=$(mktemp "$PWD/.cli-resume-write-qualification.XXXXXX")
path=/workspace/ASES/.cli-resume-write-qualification.qTirA6
exit=0

$ printf 'CLI-resume-write-qualification\n' > "/workspace/ASES/.cli-resume-write-qualification.qTirA6"
exit=0

$ cat "$scratch_file"
CLI-resume-write-qualification
exit=0

$ sha256sum "$scratch_file"
5df5b1d987cf7746296dc2fc3b4de4bcd8e66fa67993cc216f81671d4409ac7b  /workspace/ASES/.cli-resume-write-qualification.qTirA6
exit=0

$ rm -- "$scratch_file"
exit=0

$ test ! -e "$scratch_file"
exit=0

$ git status --short
[no output]
exit=0

$ command -v opencode
[no output; command not found]
exit=1
```

The working filesystem mount is `rw`; OpenCode is not installed. Qualification
token: `WNVPSBOOT11-CLI-WRITE`.

## ASES Rust test receipts

The test ran on public `ubuntu-latest`; no private workflow, paid runner,
provider, paid usage, or model inference was used. Workflow:
`.github/workflows/resource-reservation-boundary-replay.yml`.

### Frozen source control and A1 replay

On run `49108678108`, job `151063170735`, the frozen pin control target passed
48 tests. The unpatched boundary comparison produced the expected behavioral
red result: 5 passed and 4 failed (`ttl_exact_boundary`,
`reservation_exact_expiry`, `account_expiry_mock_parity`,
`shifted_forecast_mock_parity`). Applying the qualified boundary patch made all
9 comparison tests pass; the frozen control target then passed all 48 tests.

### Candidate targets

The same workflow generated the lockfile in the runner, reported SHA-256
`e645c61ce7b21bc481ec161b8f8d1b677d6b18ea054e6b33641b3464a4d40143`, and ran
these exact commands. Each returned exit 0:

```sh
cargo test --locked --test control
cargo test --locked --test launch_boundary_compare
cargo test --locked --test access
cargo test --locked --test resource_solver_functional
```

Observed summaries: 49, 9, 3 and 4 tests passed, respectively; zero failed.
Run result: `49108678108` (success), candidate commit
`5cfbf2b4d5a91782109df2565b83fcf24814773c`.

The first candidate runner exposed that the checked-in source-pin lockfile
does not contain the pinned property-test development dependencies. The
workflow now uses its established CI resolution step, `cargo generate-lockfile`,
then hashes the generated lock before running `--locked` tests. The failed
candidate test on run `49108394051` exposed a second behavioral issue: direct
mixed-account Store admission accepted a proposal without a bound attempt. The
candidate now rejects that case both at proposal validation and launch-current
revalidation. The rerun above is green. The intermediate lock artifact was
deleted; the workflow retains no artifact or cache, matching the packet
envelope. A follow-up artifact listing returned no matching artifacts.

## Falsework A11 test receipt

Branch: `codex/resource-solver-permit-adapter-a11-20261213`, commit
`3fb2528f97ca596f5f19008c7906f49c0df8d78d`.

```sh
python3 -m unittest discover -s tools/falsework/execution -p 'test_*.py'
```

Output: `Ran 307 tests`; `OK`; exit 0. Python was `3.12.14`. The branch is
clean and tracks its origin candidate. No private GitHub Actions workflow ran
for this branch.

## Local Rust tool availability

These commands were run in `/workspace/ASES`; both failed because Cargo is not
installed in the workspace (this is why the Rust tests ran in public CI):

```text
$ cargo --version
/bin/bash: line 4: cargo: command not found
exit=127

$ cargo test --locked --test control
/bin/bash: line 5: cargo: command not found
exit=127
```

## Scope and review boundary

Only synthetic fixtures and a fake native adapter were exercised. No merge,
deployment, paid usage, provider call, or other model was used. No independent
review was performed. Results establish candidate implementation behavior
under these deterministic tests; they do not establish live provider authority,
production readiness, cross-database atomicity, or financial settlement.

## Role-aware route evaluation continuation

Continuation source: `be65d06450939fdd18422dbabec74757e6c68172`; first
implementation checkpoint: `ab279389283b53fe857ed0631afd81566bd66161`.

Public workflow run `49117366825` executed on `ubuntu-26.04` with Rust/Cargo
`1.100.1`. The frozen A1 replay passed. The candidate step failed before
running candidate targets with Rust `E0308` in
`resource-control/src/route_evaluation.rs`: heterogeneous evidence types were
placed in one inferred array (`expected &Evidence<bool>`, found
`&Evidence<FamilyIdentity>`). The code now records metadata with a generic
helper.

Rerun `49117647680` on checkpoint
`5b64720e3e2c561086c85400a8da139b119a749c` passed the frozen A1 replay and all
existing candidate targets (`control` 49, `launch_boundary_compare` 9,
`access` 3, and `resource_solver_functional` 4), then failed compiling the new
target with Rust `E0061`: the percentage allowance fixture omitted its `at`
argument to `evidence_at`. The fixture now supplies the timestamp; this red
run is retained.

Public workflow run `49117889072` first passed on
`744f538ae092e0f99f9a752b7ffb8830a552718f` using `ubuntu-26.04`, `rustc
1.100.1`, and Cargo `1.100.1`. Generated lockfile SHA-256:
`e645c61ce7b21bc481ec161b8f8d1b677d6b18ea054e6b33641b3464a4d40143`.

A final gateway integration was then added to `access`: a real Unix-socket
orchestrator evaluation returned role-eligible and unreservable, and a collector
was denied the operation. Public run `49118341946` passed on
`168227b330ca64b5f4df1c0dd9b853d4b07e9a89` with the same runner, toolchain,
and generated lockfile hash. It repeated the frozen A1 replay and all five
candidate targets successfully.

Exact candidate commands and observed results:

```text
$ cargo test --locked --test control
test result: ok. 49 passed; 0 failed; exit=0

$ cargo test --locked --test launch_boundary_compare
test result: ok. 9 passed; 0 failed; exit=0

$ cargo test --locked --test access
test result: ok. 3 passed; 0 failed; exit=0

$ cargo test --locked --test resource_solver_functional
test result: ok. 4 passed; 0 failed; exit=0

$ cargo test --locked --test route_evaluation
test result: ok. 7 passed; 0 failed; exit=0
```

The frozen pinned control passed 48 tests. Its unpatched boundary comparison
produced the expected red result (5 passed, 4 failed); after applying the
retained boundary patch, all 9 comparison tests passed. Latest run URL:
https://github.com/rock-solid-sites/ASES/actions/runs/49118341946

The route integration tests use synthetic observations and assert the
controller/gateway request path, role and project scoping, exact identity,
freshness, data/funding/family/fallback checks, and absence of allocation,
reservation, and dispatch authority. No current live included-route
observation was available or queried. Results do not authorize a live route.
