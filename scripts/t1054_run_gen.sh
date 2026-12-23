#!/bin/bash
# Usage: t478_run_gen.sh  (from ~/v/vr) writes results/t478/{controls,write} logs; 2 processes at a time
R=$(cd "$(dirname "$0")/.." && pwd); O=${O:-$R/results/t1054/replay}; D=$HOME/Source/voynich-log/dl; mkdir -p $O/logs
job() { # L stage p
  PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B -u $R/scripts/t478_look.py . $D/bible $R/scripts $D $O $D "$1" "$2" "$3" > $O/logs/gen_$1_$2_$3.log 2>&1
}
export -f job; export R O D
printf '%s\n' "A controls 0" "B controls 0" "A write 0.25" "B write 0.25" "A write 0.5" "B write 0.5" "A write 1" "B write 1" | xargs -P2 -L1 bash -c 'job $0 $1 $2'
