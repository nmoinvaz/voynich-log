#!/bin/sh
# usage: sh t1682_run.sh OUTDIR [HASHSEED]   (nice -n 10; 4 processes)
OUT=$1; HS=${2:-0}
W=$(cd "$(dirname "$0")/.." && pwd)
export PYTHONHASHSEED=$HS
run() { nice -n 10 python3 -I -B -u $W/scripts/t1682_recount.py $W/dl $W/dl/bible $OUT "$@"; }
run controls ZL3b & run controls IT2a & 
wait
run counts
run forecast ZL3b & run forecast IT2a &
wait
