#!/bin/sh
# Five runs under PYTHONHASHSEED 0-4, compared byte for byte.
# Usage, from the repository root: sh scripts/t1536_run.sh DL SCRATCH
set -eu
out=results/t1536
for k in 0 1 2 3 4; do
    env PYTHONHASHSEED=$k nice -n 10 python3.14 -B -s scripts/t1536_recount.py \
        "$1" results/compare8_cache.json "$2/r$k" > "$2/r$k.out"
    echo "recount seed $k exit 0"
    env PYTHONHASHSEED=$k nice -n 10 python3.14 -B -s scripts/t1536_check.py results/t046_047.md \
        results/compare8_cache.json "$2/r$k/recount.csv" $out/blind.csv "$2/r$k/checks.csv" > "$2/r$k.check"
    echo "check seed $k exit 0"
done
for k in 1 2 3 4; do
    cmp "$2/r0/recount.csv" "$2/r$k/recount.csv"
    cmp "$2/r0/checks.csv" "$2/r$k/checks.csv"
    cmp "$2/r0.out" "$2/r$k.out"
    cmp "$2/r0.check" "$2/r$k.check"
done
echo "cmp seeds 0-4 identical"
cp "$2/r0/recount.csv" "$2/r0/checks.csv" $out/
cp "$2/r0.out" $out/recount.out
cp "$2/r0.check" $out/check.out
