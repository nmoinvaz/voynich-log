#!/bin/sh
# usage: t1625_repeat.sh DL SCRATCH: remake every output under hash seeds 0 to 4 and compare
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
dl=$1
for seed in 0 1 2 3 4; do
    out=$2/t1625_seed$seed
    mkdir -p "$out"
    for phase in pairs control score; do
        env PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s "$root/scripts/t1625.py" "$phase" "$dl" --out "$out"
    done
    for f in pairs.json pairs.md control.json control.md score.json score.md; do
        cmp "$root/results/t1625/$f" "$out/$f"
    done
    echo "seed $seed: 6 outputs identical"
done
