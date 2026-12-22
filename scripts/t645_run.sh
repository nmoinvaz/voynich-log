#!/bin/sh
# t645_run.sh W D R WORKERS PHASE...: T645's phases (control, main, report) at T538's budget, run from voynich-research; R is results/t645
W=$1; D=$2; R=$3; N=$4; shift 4
export VOYNICH_ANNEAL="$W/solver/target/release/anneal" VOYNICH_ORDER=5 VOYNICH_INIT_NOISE=0.001
mkdir -p "$R"
for p in "$@"; do
    nice -n 10 ~/.local/bin/python3.14 -P -s -B "$W/scripts/t645_solve.py" . "$D/bible" "$W/scripts" "$D" "$R" "$N" "$p" 1000000 128 > "$R/$p.log" 2>&1
    e=$?
  echo "$p exit $e $(date +%T)" >> "$R/done.txt"; [ $e -eq 0 ] || exit $e
done
echo "all done" >> "$R/done.txt"
