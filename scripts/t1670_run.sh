#!/bin/bash
# usage: t1670_run.sh DL SCRATCH
# Makes the counts and forecast into results/t1670 under hash seed 0 and again in SCRATCH under seed 1,
# both at once, and compares the two.
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1 again=$2/again
mkdir -p "$again" results/t1670
env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1670.py forecast "$dl" &
first=$!
env PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s scripts/t1670.py forecast "$dl" --out "$again" &
second=$!
wait "$first"; a=$?
wait "$second"; b=$?
echo "seed 0 forecast exit $a"
echo "seed 1 forecast exit $b"
[ "$a" = 0 ] && [ "$b" = 0 ] || exit 1
failed=0
for f in counts.json counts.md forecast.json forecast.md; do
    cmp "results/t1670/$f" "$again/$f" || failed=1
done
echo "differences: $failed"
exit $failed
