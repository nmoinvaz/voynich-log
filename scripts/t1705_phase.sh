#!/bin/bash
# usage: t1705_phase.sh PHASE DL   (IT2a, then GC2a, one process)
set -u
cd "$(dirname "$0")/.." || exit 1
failed=0
for file in IT2a GC2a; do
    PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1705.py "$1" "$file" "$2"
    code=$?
    echo "$1 $file exit $code"
    [ $code -eq 0 ] || failed=1
done
exit $failed
