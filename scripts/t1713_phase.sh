#!/usr/bin/env bash
# Run one T1713 phase for IT2a, then GC2a. Usage: t1713_phase.sh PHASE DL [OUT]
set -u
cd "$(dirname "$0")/.." || exit 1
phase=$1 dl=$2 out=${3:-results/t1713}
status=0
for name in IT2a GC2a; do
    py -3.10 -B -s scripts/t1713_lean.py "$phase" "$name" "$dl" --out "$out"
    code=$?
    echo "$phase $name exit $code"
    [ "$code" -eq 0 ] || status=1
done
exit "$status"
