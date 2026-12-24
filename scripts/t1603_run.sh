#!/bin/sh
# Usage: t1603_run.sh SCRATCH
cd "$(dirname "$0")/.." || exit 1
files="checks.csv unstated.csv reviewed.json"
for run in 1 2; do
    nice -n 10 python3.14 -I -B scripts/t1603_reviewed.py "$1/run$run"
    echo "reviewed run $run exit $?"
done
for f in $files; do cmp "$1/run1/$f" "$1/run2/$f"; echo "cmp run1 run2 $f exit $?"; done
for k in 0 1 2 3 4; do
    env PYTHONHASHSEED=$k nice -n 10 python3.14 -B -s scripts/t1603_reviewed.py "$1/hash$k"
    echo "hash seed $k exit $?"
    for f in $files; do cmp "$1/run1/$f" "$1/hash$k/$f"; echo "cmp run1 hash$k $f exit $?"; done
done
for f in $files; do cp "$1/run1/$f" "results/t1603/$f"; done
nice -n 10 python3.14 -I -B scripts/t1603_recount.py "$1/blind.json"
echo "blind rerun exit $?"
cmp results/t1603/blind.json "$1/blind.json"
echo "cmp blind exit $?"
