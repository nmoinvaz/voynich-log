#!/bin/bash
# usage: t1735_repeat.sh DL SCRATCH
# Remakes every committed output under hash seeds 1 to 4 and compares it with results/t1735.
set -u
cd "$(dirname "$0")/.." || exit 1
failed=0
for seed in 1 2 3 4; do
    out=$2/seed$seed
    mkdir -p "$out"
    for phase in counts calibration forecast size control score; do
        [ -f "results/t1735/$phase.json" ] || continue
        PYTHONHASHSEED=$seed bash scripts/t1735_phase.sh "$phase" "$1" "$out" || failed=1
        if cmp "results/t1735/$phase.json" "$out/$phase.json"; then
            echo "seed $seed $phase same"
        else
            failed=1
        fi
    done
done
echo "differences: $failed"
exit $failed
