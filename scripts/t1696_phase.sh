#!/bin/bash
# usage: t1696_phase.sh PHASE DL [LOG]   (IT2a then GC2a, one process)
set -u
cd "$(dirname "$0")/.." || exit 1
export PYTHONHASHSEED=0
[ $# -ge 3 ] && exec >"$3" 2>&1
failed=0
for file in IT2a GC2a; do
    python -B -s scripts/t1696.py "$1" "$file" "$2"
    code=$?
    echo "$1 $file exit $code"
    [ $code -eq 0 ] || failed=1
done
echo "$1 done $failed"
exit $failed
