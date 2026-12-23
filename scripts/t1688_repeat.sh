#!/bin/bash
# usage: t1688_repeat.sh DL SCRATCH [SEEDS...]
# Remakes every output under each hash seed, one process, and compares each with results/t1688.
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1
scratch=$2
shift 2
seeds=${*:-0 1 2 3 4}
failed=0
for seed in $seeds; do
    for file in ZL3b IT2a; do
        for phase in cells forecast control score; do
            env PYTHONHASHSEED="$seed" py -3.10 -B -s scripts/t1688.py "$phase" "$file" "$dl" --out "$scratch/seed$seed"
            echo "seed $seed $file $phase exit $?"
        done
    done
    for file in ZL3b IT2a; do
        for kind in cells forecast calibration control null_arm score; do
            cmp "results/t1688/${kind}_$file.json" "$scratch/seed$seed/${kind}_$file.json" || failed=1
        done
    done
    echo "seed $seed compared"
done
echo "differences: $failed"
exit $failed
