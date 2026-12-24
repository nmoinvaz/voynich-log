#!/bin/sh
# Usage: t1620_repeat.sh DL SCRATCH. Remakes every output, unseeded and under hash seeds 0 to 4, and compares.
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1
status=0
for seed in again 0 1 2 3 4; do
    out=$(mktemp -d "$2/t1620.XXXXXX") || exit 1
    for phase in list control score; do
        if [ "$seed" = again ]; then
            nice -n 10 python3.14 -I -B scripts/t1620.py "$phase" "$dl" --out "$out" || status=1
        else
            env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1620.py "$phase" "$dl" --out "$out" || status=1
        fi
    done
    for name in families.json families.md control.json control.md score.json score.md; do
        if cmp "$out/$name" "results/t1620/$name"; then echo "$seed $name same"; else status=1; fi
    done
done
exit $status
