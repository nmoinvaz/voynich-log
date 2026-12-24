#!/bin/bash
# usage: [SEEDS=..] t1716_repeat.sh DL SCRATCH [LOG]
# Remakes every committed output and compares it with results/t1716: all of them under hash seed 1,
# the cheap ones also under 2-4. One process.
set -u
cd "$(dirname "$0")/.." || exit 1
[ $# -ge 3 ] && exec >"$3" 2>&1
failed=0
for seed in ${SEEDS:-1 2 3 4}; do
    out=$2/seed$seed
    mkdir -p "$out"
    kinds="cells calibration control score"
    [ $seed -eq 1 ] && kinds="cells calibration forecast control score size"
    # IT2a first: GC2a's later phases read IT2a's gates
    for file in IT2a GC2a; do
        for kind in $kinds; do
            [ -f "results/t1716/${kind}_$file.json" ] || continue
            # seeds 2-4 skip the forecast, so take it from the committed run
            [ $seed -ne 1 ] && [ "$kind" = control ] && cp results/t1716/forecast_*.json "$out/"
            PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s scripts/t1716.py "$kind" "$file" "$1" --out "$out"
            echo "seed $seed $file $kind exit $?"
            if cmp "results/t1716/${kind}_$file.json" "$out/${kind}_$file.json"; then
                echo "seed $seed ${kind}_$file same"
            else
                echo "seed $seed ${kind}_$file DIFFERS"
                failed=1
            fi
        done
    done
done
echo "differences: $failed"
exit $failed
