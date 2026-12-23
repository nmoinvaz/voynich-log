#!/bin/bash
# usage: t1624_repeat.sh DL SCRATCH
# Remakes pairs, control and score in SCRATCH and compares each file with results/t1624.
cd "$(dirname "$0")/.." || exit 1
for phase in pairs control score; do
    bash scripts/t1624_run.sh "$phase" "$1" "$2" > "$2.$phase.log" 2>&1 || exit 1
    echo "$phase exit 0"
done
failed=0
for f in pairs.json pairs.md control.json control.md score.json score.md; do
    cmp "results/t1624/$f" "$2/$f" && echo "$f identical" || failed=1
done
echo "differences: $failed"
exit $failed
