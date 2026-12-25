#!/bin/sh
# t475_run.sh W D R WORKERS PHASE [HASHSEED]: one T475 phase from the research checkout, exit code appended to R/done.txt
W=$1; D=$2; R=$3; N=$4; P=$5; H=${6:-0}
PYTHONHASHSEED=$H VOYNICH_INIT_NOISE=0.001 nice -n 10 python3.14 -B -s "$W/scripts/t475_cribs.py" . "$D/bible" "$W/scripts" "$D" "$R" "$N" "$P" 1000000 128 > "$R/$P.log" 2>&1
e=$?; echo "$P exit $e" >> "$R/done.txt"; exit $e
