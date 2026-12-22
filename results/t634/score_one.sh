#!/bin/zsh
cd ~/v/vr; export PYTHONHASHSEED=0; R=~/w243/results/t634
nice -n 10 python3 -P -s -B ~/w243/scripts/t634_codebook.py . ~/w243/dl/bible ~/w243/scripts ~/w243/dl $R x score "$1" > $R/score_${1//|/_}.log 2>&1
