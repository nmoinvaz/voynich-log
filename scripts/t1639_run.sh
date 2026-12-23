#!/bin/bash
# usage: t1639_run.sh PHASE DL SCRATCH
# Makes a phase (control or score) in results/t1639 under hash seed 0, again in SCRATCH under seed 1,
# and compares the two byte for byte.
set -u
cd "$(dirname "$0")/.." || exit 1
phase=$1 dl=$2 again=$3/$1
mkdir -p "$again"
cp results/t1639/pairs.json "$again/"
[ "$phase" = score ] && cp results/t1639/control.json "$again/"
env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1639.py "$phase" "$dl"
first=$?
echo "seed 0 $phase exit $first"
[ "$first" = 0 ] || exit "$first"
env PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s scripts/t1639.py "$phase" "$dl" --out "$again"
second=$?
echo "seed 1 $phase exit $second"
[ "$second" = 0 ] || exit "$second"
failed=0
for f in "$phase.json" "$phase.md"; do
    cmp "results/t1639/$f" "$again/$f" || failed=1
done
echo "$phase differences: $failed"
exit $failed
