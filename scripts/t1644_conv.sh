#!/bin/sh
# usage: t1644_conv.sh DL SCRATCH, from the repository root
for seed in 0 1; do
    PYTHONHASHSEED=$seed py -3.10 -B -s scripts/t1644_conv.py "$1" "$2/conv$seed"
    echo "exit seed=$seed $?"
done
for name in conv_control.md conv_score.md; do
    cmp "$2/conv0/$name" "$2/conv1/$name"
    echo "exit cmp $name $?"
done
for name in control score; do
    git show "origin/runs/i1236-t1633:results/t1633/$name.md" | diff - "$2/conv0/conv_$name.md"
    echo "exit diff $name.md $?"
done
