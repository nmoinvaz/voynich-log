#!/bin/bash
# usage: t1732_repeat.sh DL SCRATCH [LOG]
# Remakes every committed output under hash seeds 1-4 and compares it with results/t1732. One process.
set -u
cd "$(dirname "$0")/.." || exit 1
[ $# -ge 3 ] && exec >"$3" 2>&1
failed=0
for seed in 1 2 3 4; do
    out=$2/seed$seed
    mkdir -p "$out"
    for phase in align control calibration forecast score; do
        file=${phase}_IT2a.json
        [ "$phase" = align ] && file=alignment.json
        [ -f "results/t1732/$file" ] || continue
        PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s scripts/t1732.py "$phase" "$1" --out "$out"
        code=$?
        echo "seed $seed $phase exit $code"
        [ $code -eq 0 ] || failed=1
        if cmp "results/t1732/$file" "$out/$file"; then
            echo "seed $seed $file same"
        else
            failed=1
        fi
    done
done
echo "differences: $failed"
exit $failed
