#!/bin/bash
# usage: t1637_run.sh PHASE DL SCRATCH
# Makes PHASE into results/t1637 under hash seed 0 and again in SCRATCH under seed 1, both at once,
# and compares the two.
set -u
cd "$(dirname "$0")/.." || exit 1
phase=$1 dl=$2 again=$3/again-$1
mkdir -p "$again" results/t1637
for f in classes.json SHA256SUMS forecast.json control.json; do
    [ -f "results/t1637/$f" ] && cp "results/t1637/$f" "$again/$f"
done
env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1637.py "$phase" "$dl" &
first=$!
env PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s scripts/t1637.py "$phase" "$dl" --out "$again" &
second=$!
wait "$first"; a=$?
wait "$second"; b=$?
echo "seed 0 $phase exit $a"
echo "seed 1 $phase exit $b"
[ "$a" = 0 ] && [ "$b" = 0 ] || exit 1
failed=0
case $phase in
    classes) files="classes.json classes.md SHA256SUMS" ;;
    *) files="$phase.json $phase.md" ;;
esac
for f in $files; do
    cmp "results/t1637/$f" "$again/$f" || failed=1
done
echo "differences: $failed"
exit $failed
