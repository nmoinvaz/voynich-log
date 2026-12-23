#!/bin/bash
# usage: t1629_repeat.sh DL SCRATCH
# Makes the pilot, the control and its cause counts again under hash seed 1 and compares each with
# results/t1629. The control failed, so there are no 200-table outputs.
set -u
cd "$(dirname "$0")/.." || exit 1
failed=0
for script in "t1629.py pilot" "t1629.py control" t1629_cause.py; do
    env PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s scripts/$script "$1" --out "$2"
    code=$?
    echo "$script exit $code"
    [ "$code" -eq 0 ] || failed=1
done
for f in pilot.json pilot.md control.json control.md cause.json cause.md; do
    cmp results/t1629/$f "$2/$f" || failed=1
    echo "$f compared"
done
echo "differences: $failed"
exit $failed
