#!/bin/sh
# usage: scripts/t1644_repeat.sh DL SCRATCH; from the repository root
for seed in 0 1; do
    PYTHONHASHSEED=$seed py -3.10 -B -s scripts/t1644_recount.py "$1" "$2/run$seed"
    echo "exit seed=$seed $?"
done
cmp "$2/run0/counts.json" "$2/run1/counts.json"
echo "exit cmp $?"
