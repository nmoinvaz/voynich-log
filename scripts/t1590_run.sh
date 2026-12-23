#!/bin/bash
# Usage: t1590_run.sh SCRATCH  (from anywhere; counts twice, compares, checks against T615's code with t252_joins stubbed)
set -u
root=$(cd "$(dirname "$0")/.." && pwd)
scratch=$1
repo=$HOME/Source/voynich-research
dl=$HOME/Source/voynich-log/dl
out=$root/results/t1590
mkdir -p "$scratch/second"

nice -n 10 python3.14 -I -B "$root/scripts/t1590_count.py" "$out"; echo "count run 1: exit $?"
nice -n 10 python3.14 -I -B "$root/scripts/t1590_count.py" "$scratch/second" >/dev/null; echo "count run 2: exit $?"
cmp "$out/counts.json" "$scratch/second/counts.json"; echo "cmp of the two runs: exit $?"
nice -n 10 python3.14 -I -B "$root/scripts/t1590_t615.py" stub "$repo" "$dl" "$scratch" "$out/t615_stub.json"; echo "T615 check, stubbed: exit $?"
