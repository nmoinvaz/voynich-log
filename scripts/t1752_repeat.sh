#!/bin/sh
# Make every step again under another hash seed and compare with the committed files.
# Usage: t1752_repeat.sh DL SCRATCH
set -eu
dl=$1 scratch=$2
here=$(dirname "$0")
out=$here/../results/t1752
export PYTHONHASHSEED=1
for phase in list size forecast control score power; do
    sh "$here/t1752_run.sh" "$phase" "$dl" "$scratch" "$scratch/parts" > "$scratch.$phase.log"
done
nice -n 10 python3.14 -B -s "$here/t1752_h1.py" "$dl" "$scratch"
for name in manuscripts size forecast control score power h1; do
    cmp "$out/$name.json" "$scratch/$name.json"
done
echo identical
