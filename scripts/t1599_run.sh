#!/usr/bin/env bash
# Usage: t1599_run.sh OUTDIR, from the repo root; data in ../../voynich-log/dl
set -e
out=$1
dl=../../voynich-log/dl
mkdir -p "$out"
python3 -I -B scripts/t1599_recount.py "$dl" "$out" > "$out/recount.log"
python3 -I -B scripts/t1599_compare.py results/t058.md "$out/recount.json" "$out/checks.csv" > "$out/compare.log"
python3 -I -B scripts/t1599_toggles.py "$dl" "$out/toggles.csv" > "$out/toggles.log"
python3 -I -B scripts/t1599_recount.py "$dl" "$out/blind_rerun" --set tokens=letters --set norm=none > "$out/blind_rerun.log"
python3 -I -B scripts/t1599_sensitivity.py "$dl" "$out/sensitivity.csv" > "$out/sensitivity.log"
