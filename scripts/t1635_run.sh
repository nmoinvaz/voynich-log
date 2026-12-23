#!/bin/bash
# usage: t1635_run.sh PHASE DL SCRATCH
# Makes PHASE into results/t1635 under hash seed 0 and again in SCRATCH under seed 1, both at once,
# and compares the two.
set -u
cd "$(dirname "$0")/.." || exit 1
phase=$1 dl=$2 again=$3/again
mkdir -p "$again" results/t1635
for f in pairs.json plant.json control.json; do
    [ -f "results/t1635/$f" ] && cp "results/t1635/$f" "$again/$f"
done
env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1635.py "$phase" "$dl" 2>"$3/$phase-0.log" &
first=$!
env PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s scripts/t1635.py "$phase" "$dl" --out "$again" 2>"$3/$phase-1.log" &
second=$!
wait "$first"; a=$?
wait "$second"; b=$?
echo "seed 0 $phase exit $a"
echo "seed 1 $phase exit $b"
[ "$a" = 0 ] && [ "$b" = 0 ] || exit 1
failed=0
for f in "$phase.json" "$phase.md"; do
    cmp "results/t1635/$f" "$again/$f" || failed=1
done
echo "differences: $failed"
exit $failed
