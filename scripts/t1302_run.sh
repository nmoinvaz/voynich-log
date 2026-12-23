#!/bin/sh
# Usage, from the repo root: scripts/t1302_run.sh DL OUT
set -eu
dl=$1
out=$2
mkdir -p "$out"
run() { nice -n 10 python3.14 -I -B scripts/t1302_recount.py "$@"; }
all="fros notilde at azwords topshare"
run grid "$dl" "$out/grid.csv"
run dropped "$dl" "$out/dropped.csv"
run run "$dl" "$out/reviewed.json" $all
for step in $all; do
    run run "$dl" "$out/no_$step.json" $(echo "$all" | tr ' ' '\n' | grep -vx "$step")
done
nice -n 10 python3.14 -I -B scripts/t1302_check.py . "$out"
