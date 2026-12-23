#!/bin/bash
# usage: t1671_repeat.sh DL SCRATCH
# Remakes every output under PYTHONHASHSEED 1 and compares each with results/t1671.
set -u
cd "$(dirname "$0")/.." || exit 1
failed=0
mkdir -p "$2"
for phase in cells forecast control score; do
    for file in IT2a GC2a; do
        [ -f "results/t1671/${phase}_$file.json" ] || continue
        PYTHONHASHSEED=1 nice -n 10 python -B -s scripts/t1671.py "$phase" "$file" "$1" --out "$2"
        code=$?
        echo "$phase $file exit $code"
        [ $code -eq 0 ] || failed=1
        cmp "results/t1671/${phase}_$file.json" "$2/${phase}_$file.json" && echo "$phase $file identical" || failed=1
    done
done
echo "failed: $failed"
exit $failed
