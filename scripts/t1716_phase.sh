#!/bin/bash
# usage: [FILES=..] t1716_phase.sh PHASE DL [LOG] [OUT]   (IT2a then GC2a by default, one process)
set -u
cd "$(dirname "$0")/.." || exit 1
export PYTHONHASHSEED=${PYTHONHASHSEED:-0}
[ $# -ge 3 ] && exec >"$3" 2>&1
extra=()
[ $# -ge 4 ] && extra=(--out "$4")
failed=0
for file in ${FILES:-IT2a GC2a}; do
    SECONDS=0
    nice -n 10 python3.14 -B -s scripts/t1716.py "$1" "$file" "$2" ${extra[@]+"${extra[@]}"}
    code=$?
    echo "$1 $file exit $code (${SECONDS} s)"
    [ $code -eq 0 ] || failed=1
done
echo "$1 done $failed"
exit $failed
