#!/bin/sh
# Make every step again under another hash seed and compare with the committed files.
# Usage: t1756_repeat.sh DL SCRATCH
set -eu
dl=$1 scratch=$2
here=$(dirname "$0")
out=$here/../results/t1756
export PYTHONHASHSEED=1
sh "$here/t1756_phase.sh" "$dl" "$scratch" "$scratch/parts" counts calibrate forecast control score
for name in counts calibration forecast control score; do
    cmp "$out/$name.json" "$scratch/$name.json"
done
echo identical
