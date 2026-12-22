#!/bin/bash
# Usage: t478_run_gen.sh  (from ~/v/vr) writes results/t478/{controls,write} logs; 4 processes at a time
R=~/w94; O=$R/results/t478; mkdir -p $O/logs
job() { # L stage p
  PYTHONHASHSEED=0 nice -n 10 python3 -P -s -B -u $R/scripts/t478_look.py . $R/dl/bible $R/scripts $R/dl $O $R/dl "$1" "$2" "$3" > $O/logs/gen_$1_$2_$3.log 2>&1
}
export -f job; export R O
printf '%s\n' "A controls 0" "B controls 0" "A write 0.25" "B write 0.25" "A write 0.5" "B write 0.5" "A write 1" "B write 1" | xargs -P4 -L1 bash -c 'job $0 $1 $2'
