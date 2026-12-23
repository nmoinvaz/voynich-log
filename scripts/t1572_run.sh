#!/bin/sh
# Run the recount under five hash seeds and compare every output. Usage: t1572_run.sh WORK
# WORK is a new folder for the repeat runs.
set -e
here=$(cd "$(dirname "$0")" && pwd)
out="$here/../results/t1572"
dl="$HOME/Source/voynich-log/dl"
repo="$HOME/Source/voynich-research"
log="$out/run.log"
: > "$log"
env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s "$here/t1572_blind.py" "$dl" > "$1/blind.tsv"
cmp "$1/blind.tsv" "$out/blind.tsv"
echo "blind rerun: exit 0, identical" >> "$log"
for k in 0 1 2 3 4; do
    d="$out"
    if [ "$k" != 0 ]; then d="$1/seed$k"; mkdir -p "$d"; fi
    env PYTHONHASHSEED=$k nice -n 10 python3.14 -B -s "$here/t1572_recount.py" "$dl" "$repo" "$d" > "$d/stdout.txt"
    echo "PYTHONHASHSEED=$k recount: exit $?" >> "$log"
    if [ "$k" != 0 ]; then
        for f in checks.csv values.csv loader.csv variants.csv stdout.txt; do cmp "$d/$f" "$out/$f"; done
        echo "PYTHONHASHSEED=$k outputs: identical to seed 0" >> "$log"
    fi
done
