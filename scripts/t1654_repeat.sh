#!/bin/bash
# usage: t1654_repeat.sh DL OUT SCRATCH   (run from the repository root; DL is the IVTFF folder)
DL=$1
OUT=$2
S=$3
mkdir -p "$S"
cp "$OUT/zl3b_z.csv" "$S/"
export PYTHONHASHSEED=1
python3 -B -s scripts/t1654_run.py forecast "$DL" "$S" > "$S/forecast.log" 2>&1 || { echo "forecast exit $?"; exit 1; }
python3 -B -s scripts/t1654_run.py control "$DL" "$S" > "$S/control.log" 2>&1 || { echo "control exit $?"; exit 1; }
python3 -B -s scripts/t1654_run.py score "$DL" "$S" > "$S/score.log" 2>&1 || { echo "score exit $?"; exit 1; }
rc=0
for f in calib.csv forecast_copies.csv forecast.txt control_copies.csv control.txt score.csv score_splits.csv score_variants.csv score_it2a.csv score_baseline.csv verdict.txt; do
  if cmp "$OUT/$f" "$S/$f"; then echo "identical $f"; else echo "DIFFERENT $f"; rc=1; fi
done
exit $rc
