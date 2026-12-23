#!/bin/sh
# Full recount. Usage: t1267_run.sh DL_DIR OUT_DIR  (run from the repository root)
set -e
dl=$1
out=$2
py="python3 -I -B"
$py scripts/t1267_count.py "$dl" "$out"
$py scripts/t1267_controls.py "$dl" "$out" all natural
$py scripts/t1267_count.py "$dl" "$out/reviewed" reviewed
$py scripts/t1267_controls.py "$dl" "$out/reviewed" all reviewed
$py scripts/t1267_check.py . "$dl" "$out/reviewed" "$out/checks.csv"
$py scripts/t1267_check.py . "$dl" "$out" "$out/checks_first_pass.csv" || test $? -eq 1
$py scripts/t1267_unstated.py . "$dl" "$out/unstated.csv" "$out.work"
