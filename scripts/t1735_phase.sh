#!/bin/bash
# usage: t1735_phase.sh PHASE DL [OUT]
set -u
cd "$(dirname "$0")/.." || exit 1
export PYTHONHASHSEED=${PYTHONHASHSEED:-0}
extra=()
[ $# -ge 3 ] && extra=(--out "$3")
SECONDS=0
nice -n 10 python3.14 -B -s scripts/t1735.py "$1" "$2" ${extra[@]+"${extra[@]}"}
code=$?
echo "$1 exit $code (${SECONDS} s)"
exit $code
