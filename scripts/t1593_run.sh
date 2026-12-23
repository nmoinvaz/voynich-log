#!/bin/sh
# usage: sh scripts/t1593_run.sh OUTDIR  (run from the worktree root)
set -eu
out=$1
mkdir -p "$out"
nice -n 10 python3.14 -I -B scripts/t1593_blind.py > "$out/blind.tsv"
nice -n 10 python3.14 -I -B scripts/t1593_recount.py "$out" > "$out/recount.out" 2>/dev/null
: > "$out/drift_seeds.tsv"
for seed in 0 1 2 3 4; do
    env PYTHONHASHSEED=$seed nice -n 10 python3.14 -B -s -P scripts/t1593_drift.py "seed$seed" >> "$out/drift_seeds.tsv"
done
nice -n 10 python3.14 -I -B scripts/t1593_drift.py average >> "$out/drift_seeds.tsv"
nice -n 10 python3.14 -I -B scripts/t1593_checks.py "$out" > "$out/checks.out"
nice -n 10 python3.14 -I -B scripts/t1593_effects.py "$out" > "$out/effects.tsv" 2>/dev/null
