#!/bin/sh
# Reproduce isolated mock-only comparison; no provider calls.
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo=$(git -C "$here" rev-parse --show-toplevel)
pin=aee1d21bf50c9d358247d5e10cd7472d93bd32ff
git -C "$repo" cat-file -e "$pin^{commit}" || { echo "Fetch exact research source $pin first." >&2; exit 2; }
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT HUP INT TERM
git -C "$repo" archive "$pin" research/resource_control_v01 | tar -x -C "$scratch"
cd "$scratch/research/resource_control_v01"
python3 -m unittest discover -p 'test_*.py'
cp "$here/test_launch_boundary.py" .
if python3 -m unittest -v test_launch_boundary; then echo "Expected defects not reproduced" >&2; exit 1; fi
cd "$scratch"
patch -p1 < "$here/control-launch-boundary.patch"
cd research/resource_control_v01
python3 -m unittest discover -p 'test_*.py'
python3 mutation_checks.py
