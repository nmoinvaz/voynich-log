#!/bin/bash
# usage: t1622_repeat.sh DL SCRATCH
# Makes the control and its cause counts again under hash seed 1 and compares each with results/t1622.
# The control failed, so there are no 200-table outputs.
set -u
cd "$(dirname "$0")/.." || exit 1
for script in "t1622.py control" t1622_cause.py; do
    env PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s scripts/$script "$1" --out "$2"
    echo "$script exit $?"
done
failed=0
for f in control.json control.md cause.json cause.md; do
    cmp results/t1622/$f "$2/$f" || failed=1
    echo "$f compared"
done
echo "differences: $failed"
exit $failed
