#!/bin/bash
# usage: t1681_repeat.sh DL SCRATCH [HASHSEED]
# Remakes every output in results/t1681 into SCRATCH in phase order (each phase reads the earlier ones from
# SCRATCH), one process at a time, and compares each with the committed file.
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1
out=$2/seed${3:-default}
if [ -n "${3:-}" ]; then export PYTHONHASHSEED=$3; fi
failed=0
for phase in cells forecast control score; do
    for file in GC2a IT2a; do
        [ -f "results/t1681/${phase}_$file.json" ] || continue
        py -3.10 -B -s scripts/t1681_lean.py "$phase" "$file" "$dl" --out "$out"
        echo "seed ${3:-default} $file $phase exit $?"
        cmp "results/t1681/${phase}_$file.json" "$out/${phase}_$file.json" || failed=1
    done
done
echo "differences: $failed"
exit $failed
