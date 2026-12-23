#!/bin/bash
# Usage: t1590_after.sh SCRATCH  (run once the counts are pushed: imports the closed scripts)
set -u
root=$(cd "$(dirname "$0")/.." && pwd)
scratch=$1
repo=$HOME/Source/voynich-research
dl=$HOME/Source/voynich-log/dl
out=$root/results/t1590
mkdir -p "$scratch/t628" "$scratch/work" "$scratch/second"

nice -n 10 python3.14 -I -B "$root/scripts/t1590_t615.py" real "$repo" "$dl" "$scratch" "$out/t615_real.json" >/dev/null; echo "T615 check, real t252_joins: exit $?"
nice -n 10 python3.14 -I -B -u "$root/scripts/t628_local_parts.py" "$repo" "$dl/bible" "$scratch/work" "$dl" "$scratch/t628" controls >/dev/null; echo "T628 controls rerun: exit $?"
nice -n 10 python3.14 -I -B "$root/scripts/t1590_effects.py" "$out/effects.json"; echo "effects: exit $?"
nice -n 10 python3.14 -I -B "$root/scripts/t1590_checks.py" "$scratch/t628"; echo "checks: exit $?"

cp "$out/checks.csv" "$scratch/second/checks.csv"; cp "$out/effects.json" "$scratch/second/effects.json"
nice -n 10 python3.14 -I -B "$root/scripts/t1590_effects.py" "$out/effects.json" >/dev/null
nice -n 10 python3.14 -I -B "$root/scripts/t1590_checks.py" "$scratch/t628" >/dev/null
cmp "$out/checks.csv" "$scratch/second/checks.csv"; echo "cmp checks.csv, two runs: exit $?"
cmp "$out/effects.json" "$scratch/second/effects.json"; echo "cmp effects.json, two runs: exit $?"
