#!/bin/sh
# Run the adopted pass twice and compare. Usage: t1586_adopted.sh SCRATCH
set -e
cd "$(dirname "$0")/.."
mkdir -p "$1/run2"
export PYTHONHASHSEED=0
nice -n 10 python3 -B -s scripts/t1586_adopted.py "$HOME/Source/voynich-log/dl" results/t1586
nice -n 10 python3 -B -s scripts/t1586_adopted.py "$HOME/Source/voynich-log/dl" "$1/run2"
cmp results/t1586/adopted.json "$1/run2/adopted.json"
cmp results/t1586/checks.csv "$1/run2/checks.csv"
