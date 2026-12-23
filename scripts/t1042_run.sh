#!/bin/bash
# usage: t1042_run.sh OUTDIR [DL]  (run from the worktree root; DL defaults to ~/Source/voynich-log/dl)
set -e
OUT="$1"; DL="${2:-$HOME/Source/voynich-log/dl}"; WT="$(pwd)"
mkdir -p "$OUT"
python3 -I -B scripts/t1042_recount.py "$OUT" "$DL"
python3 -I -B scripts/t1042_compare.py "$OUT" "$DL" > "$OUT/compare.log"
python3 -I -B scripts/t1042_vs_t948.py "$OUT" "$DL" "$WT" blind > "$OUT/vs_blind.log"
python3 -I -B scripts/t1042_vs_t948.py "$OUT" "$DL" "$WT" reviewed > "$OUT/vs_reviewed.log"
