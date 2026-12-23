#!/bin/bash
# Remakes every output under PYTHONHASHSEED 0 to 4 and compares it with the committed one.
# Usage: t1693_repeat.sh DL SCRATCH
set -u
dl=$1
scratch=$2
cd "$(dirname "$0")/.." || exit 1
run() {
    local name=$1 seed phase out
    for seed in 0 1 2 3 4; do
        out=$scratch/$seed
        mkdir -p "$out"
        for phase in counts forecast control score; do
            env PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s scripts/t1693.py "$phase" "$name" "$dl" --out "$out" || return 1
            if cmp "results/t1693/${phase}_$name.json" "$out/${phase}_$name.json"; then
                echo "seed $seed ${phase}_$name same"
            else
                echo "seed $seed ${phase}_$name DIFFERS"
                return 1
            fi
        done
    done
}
run IT2a &
first=$!
run GC2a &
second=$!
status=0
wait "$first" || status=1
wait "$second" || status=1
echo "repeat exit $status"
exit "$status"
