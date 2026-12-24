#!/bin/sh
# Usage, from the worktree root: sh scripts/t1621_run.sh REPO DL SCRATCH
set -eu
repo=$1 dl=$2 scratch=$3 out=results/t1621
mkdir -p "$scratch"
run() {  # run SEED OUTDIR
    mkdir -p "$2"
    for s in control calib; do
        env PYTHONHASHSEED="$1" nice -n 10 python3.14 -B -s "scripts/t1621_$s.py" "$repo" "$dl" "$scratch" "$2/$s.txt" >/dev/null
    done
    env PYTHONHASHSEED="$1" nice -n 10 python3.14 -B -s scripts/t1621_describe.py "$repo" "$dl" "$2/describe.txt" >/dev/null
}
run 0 "$out"
for seed in 0 1 2 3 4; do
    run "$seed" "$scratch/seed$seed"
    for f in control calib describe; do cmp "$out/$f.txt" "$scratch/seed$seed/$f.txt"; done
    echo "seed $seed identical"
done
