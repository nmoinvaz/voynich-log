#!/usr/bin/env bash
# Usage: t1694_repeat.sh DL SCRATCH
# Remakes the counts, forecasts and sensitivity file under PYTHONHASHSEED 0 to 4 and compares them with results/t1694.
set -u
dl=$1
scratch=$2
root=$(cd "$(dirname "$0")/.." && pwd)
bad=0
for seed in 0 1 2 3 4; do
    out="$scratch/hs$seed"
    mkdir -p "$out"
    for phase in counts forecast; do
        PYTHONHASHSEED=$seed python -B -s "$root/scripts/t1694_run.py" "$phase" "$dl" --out "$out" > /dev/null
        code=$?
        echo "seed $seed $phase exit $code"
        [ $code -eq 0 ] || bad=1
    done
    PYTHONHASHSEED=$seed python -B -s "$root/scripts/t1694_sensitivity.py" "$dl" --out "$out" > /dev/null
    code=$?
    echo "seed $seed sensitivity exit $code"
    [ $code -eq 0 ] || bad=1
    for name in counts_IT2a counts_GC2a forecast_IT2a forecast_GC2a sensitivity; do
        cmp "$out/$name.json" "$root/results/t1694/$name.json"
        code=$?
        echo "seed $seed $name cmp $code"
        [ $code -eq 0 ] || bad=1
    done
done
echo "done, failed=$bad"
exit $bad
