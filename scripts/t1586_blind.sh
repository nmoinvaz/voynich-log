#!/bin/sh
# Run the blind pass twice and compare. Usage: t1586_blind.sh SCRATCH
set -e
cd "$(dirname "$0")/.."
export PYTHONHASHSEED=0
nice -n 10 python3 -B -s scripts/t1586_recount.py "$HOME/Source/voynich-log/dl" results/t1586/blind.json
nice -n 10 python3 -B -s scripts/t1586_recount.py "$HOME/Source/voynich-log/dl" "$1/blind2.json"
cmp results/t1586/blind.json "$1/blind2.json"
