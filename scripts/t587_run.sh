#!/bin/sh
# t587_run.sh W D R WORKERS: T587's phases at T538's budget, run from voynich-research; R is the output folder
W=$1; D=$2; R=$3; N=$4
export VOYNICH_ANNEAL="$W/solver/target/release/anneal" VOYNICH_ORDER=5 VOYNICH_INIT_NOISE=0.001
run() {
  nice -n 10 ~/.local/bin/python3.14 -P -s -B "$W/scripts/t587_solve.py" . "$D/bible" "$W/scripts" "$D" "$R" "$N" "$1" 1000000 128 > "$R/$1.log" 2>&1
  e=$?; echo "$1 exit $e $(date +%T)" >> "$R/done.txt"; [ $e -eq 0 ] || exit $e
}
for p in blind crib report; do run $p; done
echo "all done" >> "$R/done.txt"
