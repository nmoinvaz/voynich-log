#!/bin/bash
# usage: t1622_repeat.sh DL SCRATCH
# Makes every output again under hash seed 1 and compares each with results/t1622.
set -u
cd "$(dirname "$0")/.." || exit 1
run() {
    env PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s scripts/t1622.py "$@"
    echo "$1 ${3:-} exit $?"
}
run control "$1" --out "$2"
run measure "$1" reset --out "$2" &
run measure "$1" flow --out "$2" &
wait
run score "$1" --out "$2"
failed=0
for f in control.json control.md reset.json flow.json score.json score.md; do
    cmp results/t1622/$f "$2/$f" || failed=1
    echo "$f compared"
done
echo "differences: $failed"
exit $failed
