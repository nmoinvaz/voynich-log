#!/bin/sh
# usage: t1582_twice.sh SCRATCH_DIR, run from scripts/
for n in 1 2; do
    nice -n 10 python3.14 -B -s t1582_final.py "$1/final$n.json" 2> "$1/final$n.log"
    echo "run $n exit $?" >> "$1/status"
done
