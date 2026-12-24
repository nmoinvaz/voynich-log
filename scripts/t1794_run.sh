#!/bin/bash
# Usage: scripts/t1794_run.sh selftest|gate|manuscript SCRATCH
cd "$(dirname "$0")/.." || exit 1
step=$1
work=$2/h1
out=results/t1794
mkdir -p "$out" "$work"

nice -n 10 env PYTHONHASHSEED=0 python3.14 -B -s scripts/t1794_run.py "$step" "$out" > "$out/$step.txt" 2>&1
first=$?
echo "seed 0 exit $first"
nice -n 10 env PYTHONHASHSEED=1 python3.14 -B -s scripts/t1794_run.py "$step" "$work" > "$work/$step.txt" 2>&1
second=$?
echo "seed 1 exit $second"
[ "$first" -eq 0 ] && [ "$second" -eq 0 ] || exit 1

status=0
for name in "$step.txt" "$step.json"; do
    [ -f "$out/$name" ] || continue
    cmp "$out/$name" "$work/$name"
    code=$?
    echo "cmp $name exit $code"
    [ "$code" -eq 0 ] || status=1
done
exit $status
