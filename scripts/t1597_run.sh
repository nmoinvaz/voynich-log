#!/bin/sh
# Usage, from the worktree root: sh scripts/t1597_run.sh DL REPO WORK OUT
set -e
DL=$1 REPO=$2 WORK=$3 OUT=$4
mkdir -p "$WORK" "$OUT"
python3 -I -B scripts/t1597_blind.py "$DL/cantus/csv/chant.csv" > "$OUT/blind.json"
python3 -I -B scripts/t1597_recount.py "$DL/cantus/csv/chant.csv" "$OUT"
python3 -I -B scripts/t1597_compare.py "$DL/cantus/csv/chant.csv" "$OUT"
python3 -B scripts/t1597_cross.py "$DL" "$OUT" "$REPO" "$WORK"
python3 -I -B scripts/t1597_posthoc.py "$DL/cantus/csv/chant.csv" "$OUT"
