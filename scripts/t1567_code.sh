#!/bin/bash
# usage: scripts/t1567_code.sh  (from the worktree root)
out=results/t1567
: > "$out/exit_codes_code.txt"
for run in run1 run2; do
    nice -n 10 python3.14 -I -B scripts/t1567_unstated.py "$out/$run/code_convention.txt"
    echo "$run unstated $?" >> "$out/exit_codes_code.txt"
done
cmp "$out/run1/code_convention.txt" "$out/run2/code_convention.txt"
echo "cmp code_convention.txt $?" >> "$out/exit_codes_code.txt"
nice -n 10 python3.14 -I -B scripts/t1567_after.py > "$out/after.txt"
echo "after $?" >> "$out/exit_codes_code.txt"
nice -n 10 python3.14 -I -B scripts/t1567_checks.py
echo "checks $?" >> "$out/exit_codes_code.txt"
cat "$out/exit_codes_code.txt" "$out/run1/code_convention.txt"
