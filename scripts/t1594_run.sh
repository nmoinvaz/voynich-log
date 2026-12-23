#!/bin/sh
# Judged run, a second run and hash seeds 0-4, compared byte for byte.
# Usage, from the repo root: sh scripts/t1594_run.sh DL_IVTFF SCRATCH_DIR
dl=$1
tmp=$2
out=results/t1594
mkdir -p "$tmp/second"
python3 -I -B scripts/t1594_recount.py "$dl" "$out" > /dev/null || exit 1
python3 -I -B scripts/t1594_compare.py "$dl" "$out" > /dev/null || exit 1
python3 -I -B scripts/t1594_recount.py "$dl" "$tmp/second" > /dev/null || exit 1
python3 -I -B scripts/t1594_compare.py "$dl" "$tmp/second" > /dev/null || exit 1
for f in recount.json checks.csv toggles.csv spreads.json summary.txt; do
    cmp "$out/$f" "$tmp/second/$f" || exit 1
    echo "second run: $f identical"
done
for seed in 0 1 2 3 4; do
    PYTHONHASHSEED=$seed python3 -B -s scripts/t1594_recount.py "$dl" "$tmp/seed$seed" > /dev/null || exit 1
    cmp "$out/recount.json" "$tmp/seed$seed/recount.json" || exit 1
    echo "hash seed $seed: recount.json identical"
done
