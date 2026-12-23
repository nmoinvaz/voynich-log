#!/bin/bash
# usage: t1464_run_delete.sh DATA OUTDIR  (loader variant: letters inside {...} deleted)
D=$1; O=$2; mkdir -p "$O"
for job in "c delete" "c2 delete ZL" "c2 delete IT2a" "cplant delete"; do
  tag=$(echo $job | tr ' ' '_')
  nice -n 10 python3 -I -B -u "$(dirname "$0")/t1464_recount.py" "$D" "$O" $job > "$O/log_$tag.txt" 2>&1 &
done
wait
