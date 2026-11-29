# AppVeyor CI portability pilot — compute-credit registry

Status: experimental evidence. Authority: experimental. Program: ASES.
Task identity: `compute-credit-registry` (provider-neutral).
Pinned revision: `1aa19e84cc62dbec893a299dde55cd22162f7b09` on `main`.
Recorded: 2026-11-29.

## Purpose

Establish whether the provider-independent validation step already used in GitHub
Actions can execute unchanged on a second hosted CI provider, and what the run
actually produced. The task is the existing workflow
`.github/workflows/compute-credit-registry.yml`: Python 3.12 plus
`python3 data/compute-credits/validate.py`. No repository or workflow change was
made for the pilot; provider configuration lives in AppVeyor project settings.

## Result

| Field | Value |
| --- | --- |
| Provider | AppVeyor (hosted, public repository) |
| Project | `rock-solid-sites/ases` (existing, reused) |
| Accepted build | **1.0.7**, build id `55187071`, status success |
| Commit | `1aa19e84cc62dbec893a299dde55cd22162f7b09` |
| Branch | `main` |
| Start / finish (UTC) | 2026-11-29T07:11:42Z / 07:14:43Z |
| Wall time | 3 min 01 s (checkout ~2 m 57 s; script execution ~2 s) |
| Runner | `appveyor-vm`, Linux 6.17.0-1013-azure, Ubuntu 24.04.1, x86_64 |
| CPU | 2 vCPU |
| Memory | 5.6 GiB total, 4.9 GiB available, 2.0 GiB swap |
| Default `python3` | 3.14.5 |
| Interpreter used | `/home/appveyor/.pyenv/shims/python3.12` → Python 3.12.3 |
| Validator output | `Registry valid` |
| Exit status | 0 |

Log: `appveyor-build-1.0.7-success.log`.

## Negative evidence (retained deliberately)

Two earlier runs are part of the result, because a CI success status alone does not
establish that the intended computation occurred.

| Run | Version | Status | Finding |
| --- | --- | --- | --- |
| 1 | 1.0.2 | success | **Vacuous.** A `cmd:` block scalar was serialised as folded text; the log shows the phase start and completion 3 s later with no command output. A green status with no evidence. Not counted. |
| 2 | 1.0.6 | failed | **Guard worked.** The image's `python3` is 3.14.5; an explicit assertion required 3.12, so the run stopped with `AssertionError: 3.14.5` and the validator never ran. |
| 3 | 1.0.7 | success | Interpreter selected explicitly; validator ran; output captured. |

Logs: `appveyor-build-1.0.2-vacuous.log`, `appveyor-build-1.0.6-guard-failure.log`.

## Local comparison (same revision)

Source obtained from the codeload tarball for the pinned SHA (a `git clone` failed
with `early EOF` on this host), extracted, then:

```
python data/compute-credits/validate.py
```

| Field | Value |
| --- | --- |
| Python | 3.12.5 |
| Output | `Registry valid` |
| Exit | 0 |

The hosted run used Python 3.12.3; the patch-level difference does not affect the
validator. Both runs produced the same result at the same revision.

## Applied configuration (manual-only template)

The following is the exact YAML applied to the AppVeyor project's **settings**, not a
repository file. It is published as a template only. There is no root `appveyor.yml`
in the repository and this document does not create one.

```yaml
version: 1.0.{build}
image: Ubuntu2404
build: off
skip_tags: true
test_script:
- python3 --version
- bash -c 'set -euo pipefail; PY=""; for c in python3.12 python3.13 python3 python3.11; do if command -v "$c" >/dev/null 2>&1; then if "$c" -c "import sys; raise SystemExit(0 if sys.version_info[:2]==(3,12) else 1)" 2>/dev/null; then PY="$(command -v "$c")"; break; fi; fi; done; if [ -z "$PY" ]; then echo NO_PYTHON_3_12_FOUND; ls -1 /usr/bin/python3* /usr/local/bin/python3* 2>/dev/null || true; exit 1; fi; echo "PYTHON312=$PY"; "$PY" --version; echo "$PY" > /tmp/py312.path'
- bash -c 'set -euo pipefail; PY="$(cat /tmp/py312.path)"; echo "== machine =="; uname -a; echo "== cpu =="; nproc; echo "== memory =="; free -h; echo "== revision =="; git rev-parse HEAD; echo "== validator =="; "$PY" data/compute-credits/validate.py'
```

Interpreter selection is explicit because `python3` on this image is not 3.12. Silent
acceptance of the default interpreter would run the validator on an unintended Python.

Automatic push and pull-request builds were disabled in project settings; the run was
started manually. Triggers were not modified by this document.

## Reproduction

1. A user-level API key scoped to the account enables the account-prefixed routes.
2. Apply the YAML above to the project's YAML settings (plain text).
3. Start one build pinned to a full commit SHA, on `main`.
4. Poll the project build endpoint and read the job log.
5. Accept the run only if the log contains the validator output, the pinned SHA from
   `git rev-parse HEAD`, and Python 3.12.

A successful status without command output is not acceptance.

## API paths observed

| Purpose | Path |
| --- | --- |
| list projects | `GET /api/account/{account}/projects` |
| project detail | `GET /api/projects/{account}/{slug}` |
| read/set YAML | `GET|PUT /api/projects/{account}/{slug}/settings/yaml` |
| start build | `POST /api/account/{account}/builds` |
| build status | `GET /api/projects/{account}/{slug}/build/{version}` |
| job log | `GET /api/buildjobs/{jobId}/log` |

With a user-level (v2) key, account-scoped routes require the `/api/account/{account}/`
prefix. `/api/builds` and `/api/builds/{id}` do not resolve under that key.

## Constraints observed

One hosted concurrent job; free public tier; no paid usage; no secrets or credentials
in the build; no repository change; GitHub workflows untouched; no GitHub Actions
dispatch.

## Manifest

| File | Content |
| --- | --- |
| `README.md` | this record |
| `appveyor.yml.txt` | exact applied YAML |
| `appveyor-build-1.0.7-success.log` | accepted run log |
| `appveyor-build-1.0.6-guard-failure.log` | version-guard failure |
| `appveyor-build-1.0.2-vacuous.log` | vacuous success |

SHA-256 values are recorded in `MANIFEST.sha256`.
