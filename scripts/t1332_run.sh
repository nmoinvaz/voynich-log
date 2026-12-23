#!/bin/bash
# T1332 pipeline. Run from the checkout root. Two processes at a time, nice 10.
set -e
OUT=${1:-results/t1332}
mkdir -p $OUT/first_pass $OUT/final
for r in ZL3b-n IT2a-n; do
  nice -n 10 python3 -I -B scripts/t1332_recount.py dl $OUT/first_pass $r first 10000 &
done
wait
nice -n 10 python3 -I -B scripts/t1332_checks.py results/t708/t708.md $OUT/first_pass/checks_first.csv first \
  $OUT/first_pass/recount_ZL3b-n_first.json $OUT/first_pass/recount_IT2a-n_first.json
nice -n 10 python3 -I -B scripts/t1332_recount.py dl $OUT/final ZL3b-n final 10000 &
wait
nice -n 10 python3 -I -B scripts/t1332_recount.py dl $OUT/final IT2a-n final 10000 $OUT/final/recount_ZL3b-n_final.json &
wait
nice -n 10 python3 -I -B scripts/t1332_checks.py results/t708/t708.md $OUT/checks.csv final \
  $OUT/final/recount_ZL3b-n_final.json $OUT/final/recount_IT2a-n_final.json
nice -n 10 python3 -I -B scripts/t1332_controls.py dl results/t658/plan.md results/t358_ZL3b-n.md results/t358_IT2a-n.md \
  $OUT/final/recount_ZL3b-n_final.json $OUT/controls.csv
nice -n 10 python3 -I -B scripts/t1332_effects.py dl $OUT/effects.csv
