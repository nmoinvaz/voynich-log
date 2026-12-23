#!/bin/bash
# usage: t1042_run.sh OUTDIR  (run from the worktree root)
set -e
OUT="$1"; DL=C:/Users/nathan/Source/voynich-log/dl; WT=C:/Users/nathan/Source/voynich-log-wt/t1042
mkdir -p "$OUT"
python3 -I -B scripts/t1042_recount.py "$OUT" "$DL"
python3 -I -B scripts/t1042_compare.py "$OUT" "$DL" > "$OUT/compare.log"
python3 -I -B scripts/t1042_vs_t948.py "$OUT" "$DL" "$WT" blind > "$OUT/vs_blind.log"
python3 -I -B scripts/t1042_vs_t948.py "$OUT" "$DL" "$WT" reviewed > "$OUT/vs_reviewed.log"
