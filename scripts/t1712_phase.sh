#!/bin/bash
# usage: t1712_phase.sh PHASE DL [LOG] [OUT]   (IT2a then GC2a, one process)
set -u
cd "$(dirname "$0")/.." || exit 1
export PYTHONHASHSEED=${PYTHONHASHSEED:-0}
[ $# -ge 3 ] && exec >"$3" 2>&1
extra=()
[ $# -ge 4 ] && extra=(--out "$4")
failed=0
for file in IT2a GC2a; do
    SECONDS=0
    python -B -s scripts/t1712.py "$1" "$file" "$2" "${extra[@]}"
    code=$?
    echo "$1 $file exit $code (${SECONDS} s)"
    [ $code -eq 0 ] || failed=1
done
echo "$1 done $failed"
exit $failed
