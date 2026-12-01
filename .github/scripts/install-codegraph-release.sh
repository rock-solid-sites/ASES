#!/usr/bin/env bash
# Install the exact reviewed upstream standalone release. Stdout: binary path.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
manifest="$here/../codegraph-release.json"
dest="${1:?installation directory required}"
# Public credential-free workers may verify the already approved digest.
# Default remains live signer attestation.
mode="${2:-attested}"
[[ $# -le 2 && ( "$mode" == attested || "$mode" == approved-digest-only ) ]] || { echo 'Invalid installer verification mode' >&2; exit 1; }
jq -e '.schema == 1 and .repository == "colbymchenry/codegraph" and .platform == "linux-x64" and .asset == "codegraph-linux-x64.tar.gz" and .signer_workflow == "colbymchenry/codegraph/.github/workflows/release.yml" and (.version|test("^[0-9]+\\.[0-9]+\\.[0-9]+$")) and .tag == ("v"+.version) and (.sha256|test("^[a-f0-9]{64}$")) and (.extraction|type == "number")' "$manifest" >/dev/null
version="$(jq -r .version "$manifest")"
sha="$(jq -r .sha256 "$manifest")"
tag="$(jq -r .tag "$manifest")"
asset="$(jq -r .asset "$manifest")"
mkdir -p "$dest/bundle"
archive="$dest/$asset"
curl --fail --silent --show-error --location --retry 2 --proto '=https' --tlsv1.2 \
  "https://github.com/colbymchenry/codegraph/releases/download/$tag/$asset" -o "$archive"
printf '%s  %s\n' "$sha" "$archive" | sha256sum -c - >&2
if [[ "$mode" == attested ]]; then
  gh attestation verify "$archive" --repo colbymchenry/codegraph --signer-workflow "$(jq -r .signer_workflow "$manifest")" >&2
else
  echo 'Approved-digest-only installation; signer attestation is an admission-time obligation, not verified by this worker' >&2
fi
tar -xzf "$archive" -C "$dest/bundle" --strip-components=1 --no-same-owner --no-same-permissions
engine="$dest/bundle/bin/codegraph"
[[ -x "$engine" && "$("$engine" --version)" == "$version" ]] || { echo 'Approved engine version mismatch' >&2; exit 1; }
printf '%s\n' "$engine"
