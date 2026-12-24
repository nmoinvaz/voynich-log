#!/bin/bash
# usage: t1711_repeat.sh DL SCRATCH
# Remakes every output under PYTHONHASHSEED 1 and compares each with results/t1711.
set -u
cd "$(dirname "$0")/.." || exit 1
failed=0
mkdir -p "$2"
for phase in counts forecast control score; do
    for file in IT2a GC2a; do
        name="${phase}_$file.json"
        [ -f "results/t1711/$name" ] || continue
        PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s scripts/t1711.py "$phase" "$file" "$1" --out "$2"
        code=$?
        echo "$phase $file exit $code"
        [ $code -eq 0 ] || failed=1
        cmp "results/t1711/$name" "$2/$name" && echo "$name identical" || failed=1
    done
done
echo "failed: $failed"
exit $failed
