#!/bin/bash
# usage: t1689_phase.sh PHASE DL [FILE...]   (runs the files side by side, IT2a and GC2a by default)
set -u
cd "$(dirname "$0")/.." || exit 1
phase=$1 dl=$2
shift 2
[ $# -gt 0 ] || set -- IT2a GC2a
pids=()
for file in "$@"; do
    nice -n 10 python3.14 -B -s scripts/t1689.py "$phase" "$file" "$dl" &
    pids+=($!)
done
failed=0
i=0
for file in "$@"; do
    wait "${pids[$i]}"
    code=$?
    echo "$phase $file exit $code"
    [ $code -eq 0 ] || failed=1
    i=$((i + 1))
done
exit $failed
