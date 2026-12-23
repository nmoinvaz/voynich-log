#!/bin/sh
# Replays the reviewed scripts under fixed hash seeds, after the blind counts were pushed.
# Usage, from the repo root: sh scripts/t1469_replay.sh RESEARCH DL OUT
set -eu
research=$1 dl=$2 out=$3
work=$(mktemp -d)
mkdir -p "$out"
for seed in 0 1 2 3 4; do
    PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s scripts/t419b_paradigms.py \
        "$research" "$dl/bible" "$work" "$dl" "$out/t419b_seed$seed.md" >/dev/null
    echo "t419b seed $seed exit $?"
done
PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t419b2_paradigm_checks.py \
    "$research" "$dl/bible" "$work" "$dl" "$out/t419b2_seed0.md" >/dev/null
echo "t419b2 seed 0 exit $?"
