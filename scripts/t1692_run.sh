#!/bin/bash
# usage: t1692_run.sh <DL> <WORK> <HASHSEED> ; writes cells, null, plant, and the checks into <WORK>
DL=$1; W=$2; S=$3
mkdir -p "$W"
export PYTHONHASHSEED=$S
nice -n 10 python3 -I -B -u scripts/t1692_recount.py cells "$DL" "$W" > "$W/cells.log"
for f in IT2a GC2a; do
  nice -n 10 python3 -I -B -u scripts/t1692_recount.py null "$DL" "$W" $f > "$W/null_$f.log" &
  nice -n 10 python3 -I -B -u scripts/t1692_recount.py plant "$DL" "$W" $f > "$W/plant_$f.log" &
done
wait
nice -n 10 python3 -I -B -u scripts/t1692_report.py "$W" "$W/out" > "$W/report.log"
