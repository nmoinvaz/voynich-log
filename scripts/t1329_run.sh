#!/bin/bash
# usage: t1329_run.sh OUT   (from the repo root)
set -e
OUT=$1
mkdir -p "$OUT"
nice -n 10 python3 -I -B scripts/t1329_recount.py dl/ivtff "$OUT" reviewed > "$OUT/reviewed.log"
nice -n 10 python3 -I -B scripts/t1329_recount.py dl/ivtff "$OUT" blind > "$OUT/blind.log"
nice -n 10 python3 -I -B scripts/t1329_sensitivity.py dl/ivtff "$OUT" > /dev/null
nice -n 10 python3 -I -B scripts/t1329_check.py "$OUT/reviewed" "$OUT/checks.csv" > "$OUT/check.log"
