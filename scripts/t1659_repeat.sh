#!/bin/bash
# usage: t1659_repeat.sh DL SCRATCH
# Remakes the forecast and control under hash seed 0 and the score under seeds 0-4, then compares.
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1 scratch=$2 failed=0
run() {
    local seed=$1 out=$scratch/seed$1
    shift
    env PYTHONHASHSEED="$seed" nice -n 10 python3.14 -B -s scripts/t1659.py "$@" --out "$out" >/dev/null
    echo "seed $seed $1 exit $?"
}
same() {
    local seed=$1 f
    shift
    for f in "$@"; do
        cmp "results/t1659/$f" "$scratch/seed$seed/$f" && echo "seed $seed $f same" || { echo "seed $seed $f differs"; failed=1; }
    done
}
run 0 power
run 0 control "$dl"
same 0 power.json power.md control.json control.md
if [ -f results/t1659/score.json ]; then
    for seed in 0 1 2 3 4; do
        mkdir -p "$scratch/seed$seed"
        cp results/t1659/power.json results/t1659/control.json "$scratch/seed$seed/"
        run "$seed" score "$dl"
        same "$seed" score.json score.md
    done
fi
echo "differences: $failed"
exit $failed
