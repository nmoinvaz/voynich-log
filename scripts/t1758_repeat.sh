#!/bin/sh
# Make every step again under another hash seed and compare with the committed files.
# Usage: t1758_repeat.sh DL SCRATCH
set -eu
dl=$1 scratch=$2
here=$(dirname "$0")
out=$here/../results/t1758
export PYTHONHASHSEED=1
for phase in counts size forecast control score sides; do
    sh "$here/t1758_run.sh" "$phase" "$dl" "$scratch"
done
for name in counts size forecast control score sides; do
    cmp "$out/$name.json" "$scratch/$name.json"
    echo "$name identical"
done
