#!/bin/sh
# Make the two steps run again under another hash seed and compare with the committed files.
# Usage: t1747_repeat.sh DL SCRATCH
set -eu
dl=$1 scratch=$2
here=$(dirname "$0")
out=$here/../results/t1747
export PYTHONHASHSEED=1
for phase in counts forecast; do
    sh "$here/t1747_run.sh" "$phase" "$dl" "$scratch" "$scratch/parts" > "$scratch.$phase.log"
done
for name in counts order forecast; do
    cmp "$out/$name.json" "$scratch/$name.json"
done
echo identical
