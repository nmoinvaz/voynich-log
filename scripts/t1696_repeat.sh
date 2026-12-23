#!/bin/bash
# usage: t1696_repeat.sh DL SCRATCH [LOG]
# Remakes every committed output under hash seeds 0-4, one process, and compares each with results/t1696.
set -u
cd "$(dirname "$0")/.." || exit 1
[ $# -ge 3 ] && exec >"$3" 2>&1
failed=0
for seed in 0 1 2 3 4; do
    out=$2/seed$seed
    # IT2a first: GC2a's score reads IT2a's control
    for file in IT2a GC2a; do
        for phase in cells forecast control score; do
            kinds=$phase
            [ "$phase" = control ] && kinds="control null_arm independent_arm"
            first=${kinds%% *}
            [ -f "results/t1696/${first}_$file.json" ] || continue
            PYTHONHASHSEED=$seed python -B -s scripts/t1696.py "$phase" "$file" "$1" --out "$out"
            echo "seed $seed $file $phase exit $?"
            for kind in $kinds; do
                if cmp "results/t1696/${kind}_$file.json" "$out/${kind}_$file.json"; then
                    echo "seed $seed ${kind}_$file same"
                else
                    failed=1
                fi
            done
        done
    done
done
echo "differences: $failed"
exit $failed
