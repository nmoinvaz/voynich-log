#!/bin/zsh
# one cell job: L m
cd ~/v/vr; export PYTHONHASHSEED=0; R=~/w243/results/t634
n=$(printf "m%03d" $(python3 -c "print(round($2*100))"))
nice -n 10 python3 -P -s -B ~/w243/scripts/t634_codebook.py . ~/w243/dl/bible ~/w243/scripts ~/w243/dl $R x cell $1 $2 > $R/cell_$1_$n.log 2>&1
