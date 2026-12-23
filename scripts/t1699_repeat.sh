#!/bin/bash
# Remakes every output under PYTHONHASHSEED 0 to 4 and compares it with the committed one.
# Usage: t1699_repeat.sh DL SCRATCH
set -u
dl=$1
scratch=$2
cd "$(dirname "$0")/.." || exit 1
run() {
    local seed=$1 name phase out
    out=$scratch/$seed
    mkdir -p "$out"
    for name in ZL3b IT2a GC2a; do
        for phase in counts forecast control score; do
            [ -f "results/t1699/${phase}_$name.json" ] || continue
            env PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s scripts/t1699.py "$phase" "$name" "$dl" --out "$out" || return 1
            if cmp "results/t1699/${phase}_$name.json" "$out/${phase}_$name.json"; then
                echo "seed $seed ${phase}_$name same"
            else
                echo "seed $seed ${phase}_$name DIFFERS"
                return 1
            fi
        done
        env PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s scripts/t1699_why.py "$name" "$dl" --out "$out" || return 1
        if cmp "results/t1699/why_$name.json" "$out/why_$name.json"; then
            echo "seed $seed why_$name same"
        else
            echo "seed $seed why_$name DIFFERS"
            return 1
        fi
    done
}
status=0
for seeds in "0 1" "2 3" "4"; do
    pids=()
    for seed in $seeds; do
        run "$seed" &
        pids+=($!)
    done
    for pid in "${pids[@]}"; do
        wait "$pid" || status=1
    done
done
echo "repeat exit $status"
exit "$status"
