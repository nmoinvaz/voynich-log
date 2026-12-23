#!/bin/bash
# usage: t1610_repeat.sh DL OUT SCRATCH   (run from the repository root)
DL=$1
OUT=$2
S=$3
mkdir -p "$S"
cp "$OUT/zl3b_z.csv" "$S/"
export PYTHONHASHSEED=1
python3 -B -s scripts/t1610.py control "$DL" "$S" > "$S/control.log" 2>&1 || { echo "control exit $?"; exit 1; }
python3 -B -s scripts/t1610.py score "$DL" "$S" > "$S/score.log" 2>&1 || { echo "score exit $?"; exit 1; }
rc=0
for f in control.csv control_draws.csv control_null.csv tokens_it2a.csv gate.txt score.csv score_groups.csv score_variants.csv score_zl3b.csv verdict.txt; do
  if cmp "$OUT/$f" "$S/$f"; then echo "identical $f"; else echo "DIFFERENT $f"; rc=1; fi
done
exit $rc
