#!/bin/bash
# usage: t1675_repeat.sh DL SCRATCH
# Remakes every output under hash seeds 0-4, one run at a time, and compares each with results/t1675.
set -u
cd "$(dirname "$0")/.." || exit 1
failed=0
for seed in 0 1 2 3 4; do
    out=$2/seed$seed
    for file in IT2a ZL3b; do
        for phase in cells forecast; do
            env PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s scripts/t1675.py $phase $file "$1" --out "$out"
            code=$?
            echo "seed $seed $file $phase exit $code"
            [ $code -eq 0 ] || failed=1
            cmp "results/t1675/${phase}_$file.json" "$out/${phase}_$file.json" || failed=1
        done
    done
    env PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s scripts/t1675_counts.py "$1" --out "$out" >/dev/null
    code=$?
    echo "seed $seed counts exit $code"
    [ $code -eq 0 ] || failed=1
    cmp results/t1675/counts.json "$out/counts.json" || failed=1
done
echo "differences or failures: $failed"
exit $failed
