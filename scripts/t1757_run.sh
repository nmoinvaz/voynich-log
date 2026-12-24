#!/bin/sh
# Count the blocks under hash seed 0, then again under seeds 1 to 4 and compare.
# Usage: t1757_run.sh DL OUT SCRATCH
set -eu
dl=$1 out=$2 scratch=$3
script=$(dirname "$0")/t1757_blocks.py
PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s "$script" "$dl" "$out"
for seed in 1 2 3 4; do
    PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s "$script" "$dl" "$scratch/seed$seed"
    cmp "$out/blocks.json" "$scratch/seed$seed/blocks.json"
    echo "seed $seed identical"
done
