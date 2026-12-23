#!/bin/sh
# usage: t1591_all.sh SCRATCH   (run from the repository root)
set -eu
again=$1/again
sh scripts/t1591_run.sh scripts/t1591_judged.py results/t1591/judged
nice -n 10 python3.14 -I -B scripts/t1591_judged.py results/t1591/judged effects
sh scripts/t1591_run.sh scripts/t1591_judged.py "$again/judged"
nice -n 10 python3.14 -I -B scripts/t1591_judged.py "$again/judged" effects
for f in results/t1591/judged/*.json; do
    cmp "$f" "$again/judged/${f##*/}"
    echo "same $f"
done
sh scripts/t1591_run.sh scripts/t1591_count.py "$again/blind"
for f in results/t1591/blind/*.json; do
    cmp "$f" "$again/blind/${f##*/}"
    echo "same $f"
done
