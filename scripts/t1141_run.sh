#!/bin/bash
# usage: t1141_run.sh OUT   (reviewed conventions, 500 draws, exact null; ~5 min)
set -e
cd "$(dirname "$0")/.."
DL=C:/Users/nathan/Source/voynich-log/dl
OUT=$1
python3 -I -B scripts/t1141_recount.py $DL $OUT --set unread=skip --set apos=skip --set trail=skip --set pages=rv \
  --set locre=strict --set alt=any --set nsym_den=occ --set nsd=pop --set join=glyphs
python3 -I -B scripts/t1141_compare.py results/t1141/published.csv $OUT/counts.csv $OUT/checks.csv reviewed
