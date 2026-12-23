#!/bin/bash
# usage: t1673_repeat.sh DL SCRATCH [HASHSEED]
# Remakes every output once, one process, GC2a then IT2a, and compares each file with results/t1673.
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1
out=$2/seed${3:-default}
if [ -n "${3:-}" ]; then export PYTHONHASHSEED=$3; fi
for file in GC2a IT2a; do
    for phase in cells forecast control score; do
        py -3.10 -B -s scripts/t1673.py "$phase" "$file" "$dl" --out "$out"
        echo "seed ${3:-default} $file $phase exit $?"
    done
done
failed=0
for file in GC2a IT2a; do
    for phase in cells forecast control score; do
        cmp "results/t1673/${phase}_$file.json" "$out/${phase}_$file.json" || failed=1
    done
done
echo "differences: $failed"
exit $failed
