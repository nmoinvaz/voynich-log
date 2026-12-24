#!/bin/bash
# usage: t1712_repeat.sh DL SCRATCH [LOG]
# Remakes every committed output and compares it with results/t1712: all of them under hash seed 1,
# the cheap ones also under 2-4. One process.
set -u
cd "$(dirname "$0")/.." || exit 1
[ $# -ge 3 ] && exec >"$3" 2>&1
failed=0
for seed in 1 2 3 4; do
    out=$2/seed$seed
    mkdir -p "$out"
    kinds="calibration control score"
    [ $seed -eq 1 ] && kinds="calibration forecast control score size"
    # IT2a first: GC2a's later phases read IT2a's gates
    for file in IT2a GC2a; do
        for kind in $kinds; do
            [ -f "results/t1712/${kind}_$file.json" ] || continue
            # seeds 2-4 skip the forecast, so take it from the committed run
            [ $seed -ne 1 ] && [ "$kind" = control ] && cp results/t1712/forecast_*.json "$out/"
            PYTHONHASHSEED=$seed python -B -s scripts/t1712.py "$kind" "$file" "$1" --out "$out"
            echo "seed $seed $file $kind exit $?"
            if cmp "results/t1712/${kind}_$file.json" "$out/${kind}_$file.json"; then
                echo "seed $seed ${kind}_$file same"
            else
                failed=1
            fi
        done
    done
done
echo "differences: $failed"
exit $failed
