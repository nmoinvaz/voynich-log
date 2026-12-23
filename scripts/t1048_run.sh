#!/bin/sh
# usage: t1048_run.sh OUTROOT   (run from the checkout root)
set -e
out=${1:-results/t1048}
for r in A B; do
  nice -n 10 python3 -I -B scripts/t1048_recount.py dl dl/t1048_zl "$out/reading$r" $r > "$out/reading$r.log"
done
nice -n 10 python3 -I -B scripts/t1048_checks.py "$out" results/t793 > "$out/checks.log"
