#!/bin/bash
# usage: t1650_repeat.sh DL SCRATCH
# Remakes pairs and forecast under hash seeds 0-4, one run at a time, and compares each with results/t1650.
set -u
cd "$(dirname "$0")/.." || exit 1
failed=0
for seed in 0 1 2 3 4; do
    for phase in pairs forecast; do
        env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1650_main.py "$phase" "$1" --out "$2/seed$seed"
        echo "seed $seed $phase exit $?"
    done
    for f in pairs.json pairs.md forecast.json forecast.md; do
        cmp "results/t1650/$f" "$2/seed$seed/$f" || failed=1
    done
    echo "seed $seed compared"
done
echo "differences: $failed"
exit $failed
