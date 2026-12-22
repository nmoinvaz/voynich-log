#!/bin/bash
# usage: t692_run_gate.sh   (from anywhere); 4 processes at nice 10
OUT=~/w295/results/t692/gate; mkdir -p $OUT/logs
cd ~/v/vr
for g in 1 2 3 5 A-1; do for k in half full neg; do for r in ZL3b IT2a; do echo "$r $g $k"; done; done; done |
  xargs -P4 -L1 bash -c 'nice -n 10 python3 -I -B -u ~/w295/scripts/t692_gate.py . ~/w295/dl/bible ~/w295/scripts ~/w295/dl '$OUT' run $0 $1 $2 > '$OUT'/logs/$0_$1_$2.log 2>&1'
echo done > $OUT/ALL_DONE
