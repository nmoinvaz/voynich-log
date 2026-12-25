#!/bin/sh
# Repeat every run under another hash seed and compare the outputs. Usage: sh scripts/t1805_rerun.sh REPO OLD
set -eu
cd "$(dirname "$0")/.."
mkdir -p "$2"
cp results/t1805/*.csv results/t1805/found.svg "$2"/
export PYTHONHASHSEED=1
for mode in dev control run; do
    nice -n 10 python3.14 -B -s scripts/t1805_align.py "$mode" "$1"
    echo "$mode exit=$?"
done
nice -n 10 python3.14 -B -s scripts/t1805_diag.py "$1"
nice -n 10 python3.14 -B -s scripts/t1805_graph.py >/dev/null
for f in "$2"/*.csv "$2"/found.svg; do
    cmp "$f" "results/t1805/${f##*/}" && echo "same ${f##*/}"
done
