#!/usr/bin/env bash
# Thin local wrapper, not a sandbox, authority check, or theorem comparator.
set -euo pipefail
export LC_ALL=C
usage() {
  printf '%s\n' 'Usage: bash harness.sh inventory | run {lean|z3|cvc5} FILE NEW_OUTPUT_DIR [SECONDS]' >&2
  exit 64
}
case "${1:-}" in
  inventory)
    [[ $# == 1 ]] || usage
    for tool in lean lake elan z3 cvc5 git timeout sha256sum; do
      if ! command -v "$tool" >/dev/null 2>&1; then
        printf '%s\tmissing\n' "$tool"
        continue
      fi
      if version=$(timeout -k 2s 5s "$tool" --version 2>&1); then
        printf '%s\tpresent\t%s\n' "$tool" "${version%%$'\n'*}"
      else
        printf '%s\tversion-probe-failed\n' "$tool"
      fi
    done
    ;;
  run)
    [[ $# == 4 || $# == 5 ]] || usage
    tool=$2; src=$3; out=$4; seconds=${5:-60}
    [[ $seconds =~ ^[1-9][0-9]{0,2}$ ]] && (( seconds <= 600 )) || usage
    case "$tool" in
      lean) file=input.lean; args=("./$file");;
      z3) file=input.smt2; args=(-smt2 "./$file");;
      cvc5) file=input.smt2; args=(--incremental --lang=smt2 "./$file");;
      *) usage;;
    esac
    [[ -f $src ]] || { printf 'Input is not a regular file\n' >&2; exit 66; }
    for dependency in timeout sha256sum; do
      command -v "$dependency" >/dev/null || { printf 'Missing %s\n' "$dependency" >&2; exit 69; }
    done
    exe=$(command -v "$tool") || { printf 'Missing %s\n' "$tool" >&2; exit 69; }
    # Resolve PATH entry before changing the working directory.
    [[ $exe = /* ]] || exe="$PWD/$exe"
    umask 077
    mkdir -- "$out"  # Never reuse or overwrite a receipt directory.
    cp -- "$src" "$out/$file"
    cd -- "$out"
    digest() { sha256sum -- "$1" | cut -d ' ' -f1; }
    input_hash=$(digest "$file")
    : > stdout.log; : > stderr.log
    started=$(date -u +%FT%TZ)
    status=blocked; rc=69
    if timeout -k 2s 5s "$exe" --version > version.log 2>&1; then
      if [[ $tool == lean ]] && ! grep -Eq '^Lean \(version 4\.19\.0([, )]|$)' version.log; then
        printf 'Expected Lean 4.19.0; refusing version substitution\n' > stderr.log
      else
        set +e
        (ulimit -f 8192; timeout -k 2s "${seconds}s" "$exe" "${args[@]}") > stdout.log 2> stderr.log
        rc=$?
        set -e
        case $rc in
          0) status=process-ok;;
          124|137) status=timeout-or-killed;;
          *) status=process-failed;;
        esac
      fi
    else
      printf 'Version probe failed\n' > stderr.log
    fi
    ended=$(date -u +%FT%TZ)
    printf 'schema\t1\ntool\t%s\ninput_sha256\t%s\nversion_sha256\t%s\nstdout_sha256\t%s\nstderr_sha256\t%s\nstarted_utc\t%s\nended_utc\t%s\nwall_limit_seconds\t%s\nstatus\t%s\nexit\t%s\nsemantic_outcome\tnot-qualified\n' \
      "$tool" "$input_hash" "$(digest version.log)" "$(digest stdout.log)" "$(digest stderr.log)" "$started" "$ended" "$seconds" "$status" "$rc" > receipt.tsv
    cat receipt.tsv
    exit "$rc"
    ;;
  *) usage;;
esac
