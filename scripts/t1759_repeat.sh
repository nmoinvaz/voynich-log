#!/bin/sh
# Make every result again under another hash seed and compare byte for byte.
# Usage: t1759_repeat.sh DL SCRATCH
set -eu
here=$(dirname "$0")
results=$here/../results/t1759
again=$2/again
mkdir -p "$again"
for step in counts size forecast control score power; do
    PYTHONHASHSEED=1 sh "$here/t1759_run.sh" "$step" "$1" "$again" "$2/parts"
    cmp "$results/$step.json" "$again/$step.json"
    echo "$step identical"
done
PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s "$here/t1759_h1.py" "$1" "$again"
cmp "$results/h1.json" "$again/h1.json"
echo "h1 identical"
