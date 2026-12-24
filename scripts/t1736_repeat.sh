#!/bin/sh
# Make all four steps again under another hash seed and compare with the committed files.
# Usage: t1736_repeat.sh DL SCRATCH
set -eu
dl=$1 scratch=$2
here=$(dirname "$0")
out=$here/../results/t1736
export PYTHONHASHSEED=1
for phase in counts forecast control score; do
    sh "$here/t1736_run.sh" "$phase" "$dl" "$scratch" "$scratch/parts" > "$scratch.$phase.log"
done
for name in counts order forecast control score; do
    cmp "$out/$name.json" "$scratch/$name.json"
done
echo identical
