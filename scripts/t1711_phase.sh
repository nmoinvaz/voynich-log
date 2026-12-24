#!/bin/bash
# usage: t1711_phase.sh PHASE DL   (IT2a and GC2a, at most 2 processes)
set -u
cd "$(dirname "$0")/.." || exit 1
PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1711.py "$1" IT2a "$2" &
it=$!
PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1711.py "$1" GC2a "$2" &
gc=$!
failed=0
wait $it
code=$?
echo "$1 IT2a exit $code"
[ $code -eq 0 ] || failed=1
wait $gc
code=$?
echo "$1 GC2a exit $code"
[ $code -eq 0 ] || failed=1
exit $failed
