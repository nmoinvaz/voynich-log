#!/bin/bash
# usage: t1464_run.sh DATA OUTDIR  (runs the four recount jobs, at most 4 processes)
D=$1; O=$2; mkdir -p "$O"
for job in "c keep" "c2 keep ZL" "c2 keep IT2a" "cplant keep"; do
  tag=$(echo $job | tr ' ' '_')
  nice -n 10 python3 -I -B -u "$(dirname "$0")/t1464_recount.py" "$D" "$O" $job > "$O/log_$tag.txt" 2>&1 &
done
wait
