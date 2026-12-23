#!/bin/bash
# usage: t1678_repeat.sh DL SCRATCH
# Remakes every output under PYTHONHASHSEED 1 and compares each with results/t1678.
set -u
cd "$(dirname "$0")/.." || exit 1
failed=0
mkdir -p "$2"
for phase in cells forecast control score; do
    for file in IT2a GC2a; do
        [ -f "results/t1678/${phase}_$file.json" ] || continue
        PYTHONHASHSEED=1 nice -n 10 python -B -s scripts/t1678.py "$phase" "$file" "$1" --out "$2"
        code=$?
        echo "$phase $file exit $code"
        [ $code -eq 0 ] || failed=1
        names="${phase}_$file.json"
        [ "$phase" = control ] && names="$names null_arm_$file.json"
        for name in $names; do
            cmp "results/t1678/$name" "$2/$name" && echo "$name identical" || failed=1
        done
    done
done
echo "failed: $failed"
exit $failed
