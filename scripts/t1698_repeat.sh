#!/bin/bash
# usage: t1698_repeat.sh DL SCRATCH
# Remakes counts, forecast and control under hash seed 0 and the score under seeds 0-4, then compares.
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1 scratch=$2 failed=0
run() {
    local seed=$1 out=$scratch/seed$1
    shift
    env PYTHONHASHSEED="$seed" py -3.10 -B -s scripts/t1698.py "$@" --out "$out" >/dev/null
    echo "seed $seed $1 exit $?"
}
same() {
    local seed=$1 f
    shift
    for f in "$@"; do
        if cmp <(tr -d '\r' < "results/t1698/$f") <(tr -d '\r' < "$scratch/seed$seed/$f"); then
            echo "seed $seed $f same"
        else
            echo "seed $seed $f differs"
            failed=1
        fi
    done
}
mkdir -p "$scratch/seed0"
run 0 counts "$dl"
same 0 counts.json counts.md
cp results/t1698/counts.json "$scratch/seed0/"
run 0 forecast "$dl"
same 0 forecast.json forecast.md
cp results/t1698/forecast.json "$scratch/seed0/"
run 0 control "$dl"
same 0 control.json control.md
if [ -f results/t1698/score.json ]; then
    for seed in 0 1 2 3 4; do
        mkdir -p "$scratch/seed$seed"
        cp results/t1698/counts.json results/t1698/forecast.json results/t1698/control.json "$scratch/seed$seed/"
        run "$seed" score "$dl"
        same "$seed" score.json score.md
    done
fi
echo "differences: $failed"
exit $failed
