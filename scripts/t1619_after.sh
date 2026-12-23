#!/bin/bash
# usage: t1619_after.sh DL SCRATCH
# Makes the null widths under hash seeds 0 and 1, compares them, and draws the control graph.
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1 again=$2/again
mkdir -p "$again"
env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1619_null.py "$dl" &
first=$!
env PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s scripts/t1619_null.py "$dl" --out "$again" &
second=$!
wait "$first"; a=$?
wait "$second"; b=$?
echo "seed 0 null exit $a"
echo "seed 1 null exit $b"
[ "$a" = 0 ] && [ "$b" = 0 ] || exit 1
failed=0
for f in null.json null.md; do
    cmp "results/t1619/$f" "$again/$f" || failed=1
done
nice -n 10 python3.14 -B -s scripts/t1619_graph.py
echo "graph exit $?"
cp results/t1619/control.svg "$again/control.svg"
nice -n 10 python3.14 -B -s scripts/t1619_graph.py > /dev/null || exit 1
cmp results/t1619/control.svg "$again/control.svg" || failed=1
echo "differences: $failed"
exit $failed
