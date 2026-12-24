#!/bin/sh
# Make every step again under another hash seed and compare with the committed files.
# Usage: t1755_repeat.sh DL SCRATCH
set -eu
dl=$1 scratch=$2
here=$(dirname "$0")
out=$here/../results/t1755
export PYTHONHASHSEED=1
for phase in counts size forecast; do
    sh "$here/t1755_run.sh" "$phase" "$dl" "$scratch" "$scratch/parts" > "$scratch.$phase.log"
done
nice -n 10 python3.14 -B -s "$here/t1755_weight.py" "$scratch"
nice -n 10 python3.14 -B -s "$here/t1755_bisect.py" "$dl" "$scratch" > "$scratch.bisect.log"
nice -n 10 python3.14 -B -s "$here/t1755_zplant.py" "$dl" "$scratch"
for name in sets pages size forecast weight bisect zplant; do
    cmp "$out/$name.json" "$scratch/$name.json"
done
echo identical
