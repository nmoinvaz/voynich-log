#!/usr/bin/env bash
# T1571: every output again, one process at a time, into OUT. Usage: bash scripts/t1571_rerun.sh OUT
set -u
out=$1
mkdir -p "$out/work"
chant=../../voynich-log/dl/cantus/csv/chant.csv
export PYTHONHASHSEED=4
step() { echo "$(date +%T) $*"; "$@" >/dev/null; echo "exit=$?"; }
step py -3.10 -B -s scripts/t1571_recount.py "$chant" "$out"
step py -3.10 -B -s scripts/t1571_checks.py "$chant" "$out/recount.json" "$out/checks.csv"
step py -3.10 -B -s scripts/t1571_blind.py "$chant" "$out/blind.txt"
step py -3.10 -B -s scripts/t1571_diag.py "$chant" "$out/diag.txt"
step py -3.10 -B -s scripts/t1571_align.py "$chant" "$out/align.txt"
for seed in 0 1 2 3 4; do
  export PYTHONHASHSEED=$seed
  step py -3.10 -B -s scripts/t1571_compare.py ../../voynich-research ../../voynich-log/dl/bible "$out/work" \
    ../../voynich-log/dl "$out/compare_$seed.txt"
done
echo "$(date +%T) done"
