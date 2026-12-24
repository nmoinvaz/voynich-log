#!/bin/sh
# Make every step again under another hash seed and compare with the committed files.
# Usage: t1761_repeat.sh DL SCRATCH
set -eu
dl=$1 scratch=$2
here=$(dirname "$0")
out=$here/../results/t1761
export PYTHONHASHSEED=1
for phase in counts size forecast control score zplant; do
    sh "$here/t1761_run.sh" "$phase" "$dl" "$scratch" "$scratch/parts" > "$scratch.$phase.log"
done
for name in sets pages size forecast control score zplant; do
    cmp "$out/$name.json" "$scratch/$name.json"
done
echo identical
