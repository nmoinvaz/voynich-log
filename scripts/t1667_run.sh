#!/bin/sh
# Usage: t1667_run.sh controls|score. Runs the step twice under two hash seeds and compares the bytes.
set -eu
cd "$(dirname "$0")/.."
step=$1
out=results/t1667/$step.json
again=$(mktemp)
PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s "scripts/t1667_$step.py" "$out"
PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s "scripts/t1667_$step.py" "$again" >/dev/null
rc=0
cmp "$out" "$again" || rc=$?
echo "cmp exit $rc"
mv "$again" ~/.Trash/"t1667_${step}_second_$$.json"
exit $rc
