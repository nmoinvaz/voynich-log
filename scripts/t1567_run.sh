#!/bin/bash
# usage: scripts/t1567_run.sh  (from the worktree root)
out=results/t1567
: > "$out/exit_codes.txt"
for run in run1 run2; do
    nice -n 10 python3.14 -I -B scripts/t1567_count.py "$out/$run"
    echo "$run count $?" >> "$out/exit_codes.txt"
done
for name in values.txt plants_ZL3b.csv plants_IT2a.csv latin.csv; do
    cmp "$out/run1/$name" "$out/run2/$name"
    echo "cmp $name $?" >> "$out/exit_codes.txt"
done
cat "$out/exit_codes.txt"
