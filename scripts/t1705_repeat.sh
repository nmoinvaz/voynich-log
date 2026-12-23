#!/bin/bash
# usage: t1705_repeat.sh DL SCRATCH
# Remakes every output under PYTHONHASHSEED 0 to 4 and compares each with results/t1705.
set -u
cd "$(dirname "$0")/.." || exit 1
failed=0
for seed in 0 1 2 3 4; do
    out="$2/seed$seed"
    mkdir -p "$out"
    for phase in cells forecast power control score; do
        for file in IT2a GC2a; do
            [ -f "results/t1705/${phase}_$file.json" ] || continue
            PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s scripts/t1705.py "$phase" "$file" "$1" --out "$out"
            code=$?
            echo "seed $seed $phase $file exit $code"
            [ $code -eq 0 ] || failed=1
            names="${phase}_$file.json"
            [ "$phase" = control ] && names="$names null_arm_$file.json"
            [ "$phase" = score ] && names="$names null_histogram_$file.json"
            for name in $names; do
                cmp "results/t1705/$name" "$out/$name" && echo "seed $seed $name identical" || failed=1
            done
        done
    done
done
echo "failed: $failed"
exit $failed
