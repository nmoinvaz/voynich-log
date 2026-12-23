#!/bin/bash
# usage: t1657_repeat.sh DL SCRATCH
# Makes the counts and forecast twice and under hash seeds 0-4, and compares with results/t1657.
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1 scratch=$2 failed=0
for run in 1 2; do
    nice -n 10 python3.14 -I -B scripts/t1657_forecast.py "$dl" "$scratch/run$run" >/dev/null
    echo "run $run exit $?"
    for f in forecast.json forecast.md; do cmp results/t1657/$f "$scratch/run$run/$f" || failed=1; done
done
for seed in 0 1 2 3 4; do
    env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1657_forecast.py "$dl" "$scratch/seed$seed" >/dev/null
    echo "seed $seed exit $?"
    for f in forecast.json forecast.md; do cmp results/t1657/$f "$scratch/seed$seed/$f" || failed=1; done
done
echo "differences: $failed"
exit $failed
