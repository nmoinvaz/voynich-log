#!/bin/bash
# usage: t1673_repeat.sh DL SCRATCH [HASHSEED]
# Remakes the outputs that exist (cells for both files, the GC2a forecast), one process, and compares each with results/t1673.
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1
out=$2/seed${3:-default}
if [ -n "${3:-}" ]; then export PYTHONHASHSEED=$3; fi
runs="GC2a:cells GC2a:forecast IT2a:cells"
for run in $runs; do
    file=${run%:*}
    phase=${run#*:}
    py -3.10 -B -s scripts/t1673.py "$phase" "$file" "$dl" --out "$out"
    echo "seed ${3:-default} $file $phase exit $?"
done
failed=0
for run in $runs; do
    file=${run%:*}
    phase=${run#*:}
    cmp "results/t1673/${phase}_$file.json" "$out/${phase}_$file.json" || failed=1
done
echo "differences: $failed"
exit $failed
