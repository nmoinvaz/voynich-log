#!/bin/sh
# usage: t1472_run.sh SEED OUTDIR   (from the worktree root)
set -e
K=$1; OUT=$2
R=$HOME/Source/voynich-research; D=$PWD/dl
mkdir -p "$OUT"
for S in t421c_stroke_halves t421c2_power_check; do
    N=${S%%_*}
    env PYTHONHASHSEED="$K" nice -n 10 python3.14 -B -s scripts/$S.py "$R" "$D/bible" "$D" "$D" "$OUT/$N.md" > /dev/null 2> "$OUT/$N.run.log"
done
