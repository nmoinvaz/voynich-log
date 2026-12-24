#!/bin/bash
# usage: t1768_run.sh gate|score
# Runs the step under PYTHONHASHSEED 0 and 1 and compares the outputs byte for byte.
cd "$(dirname "$0")/.." || exit 1
step=$1
keep=$(mktemp -d) || exit 1
for seed in 0 1; do
    env PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s "scripts/t1768_$step.py" > "results/t1768/$step.log" 2> "results/t1768/$step.err"
    rc=$?
    echo "seed $seed: python3.14 -B -s scripts/t1768_$step.py, exit $rc" | tee -a "results/t1768/$step.exit"
    [ "$rc" -eq 0 ] || exit "$rc"
    if [ "$seed" -eq 0 ]; then
        cp "results/t1768/$step.json" "results/t1768/$step.md" "$keep/"
    else
        cmp "results/t1768/$step.json" "$keep/$step.json" && cmp "results/t1768/$step.md" "$keep/$step.md"
        rc=$?
        echo "cmp seed 0 vs seed 1, json and md: exit $rc" | tee -a "results/t1768/$step.exit"
        exit "$rc"
    fi
done
