#!/bin/bash
# usage: t1681_phase.sh PHASE DL FILE...   (one process at a time, files in the order given)
set -u
cd "$(dirname "$0")/.." || exit 1
phase=$1
dl=$2
shift 2
failed=0
for file in "$@"; do
    py -3.10 -B -s scripts/t1681_lean.py "$phase" "$file" "$dl"
    code=$?
    echo "$phase $file exit $code"
    [ $code -eq 0 ] || failed=1
done
exit $failed
