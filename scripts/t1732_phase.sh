#!/bin/bash
# usage: t1732_phase.sh PHASE DL [LOG]
set -u
cd "$(dirname "$0")/.." || exit 1
export PYTHONHASHSEED=${PYTHONHASHSEED:-0}
[ $# -ge 3 ] && exec >"$3" 2>&1
SECONDS=0
nice -n 10 python3.14 -B -s scripts/t1732.py "$1" "$2"
code=$?
echo "$1 exit $code (${SECONDS} s)"
exit $code
