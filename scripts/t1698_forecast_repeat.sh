#!/bin/bash
# usage: t1698_forecast_repeat.sh DL SCRATCH
# Remakes counts and forecast under hash seeds 0 and 3 and compares them with the committed files.
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1 scratch=$2 failed=0
for seed in 0 3; do
    out=$scratch/seed$seed
    mkdir -p "$out"
    for phase in counts forecast; do
        env PYTHONHASHSEED="$seed" py -3.10 -B -s scripts/t1698.py "$phase" "$dl" --out "$out" >/dev/null
        echo "seed $seed $phase exit $?"
    done
    for f in counts.json counts.md forecast.json forecast.md; do
        if cmp <(tr -d '\r' < "results/t1698/$f") <(tr -d '\r' < "$out/$f"); then
            echo "seed $seed $f same"
        else
            echo "seed $seed $f differs"
            failed=1
        fi
    done
done
echo "differences: $failed"
exit $failed
