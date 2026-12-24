#!/bin/sh
# Second pass and checks, run twice and compared byte for byte. Run from the repository root.
for i in 1 2; do
  nice -n 10 python3.14 -I -B scripts/t1589_reviewed.py "$HOME/Source/voynich-log/dl" \
    results/t1589/reviewed$i.json > results/t1589/reviewed$i.log
  echo "reviewed run $i exit $?"
  mkdir -p results/t1589/run$i
  python3.14 -I -B scripts/t1589_checks.py results/t408/t408.md results/t1589/reviewed$i.json \
    results/t1589/run$i > results/t1589/run$i/checks.log
  echo "checks run $i exit $?"
done
for f in reviewed1.json:reviewed2.json reviewed1.log:reviewed2.log run1/checks.csv:run2/checks.csv \
    run1/unstated.csv:run2/unstated.csv run1/checks.log:run2/checks.log; do
  cmp "results/t1589/${f%:*}" "results/t1589/${f#*:}"
  echo "cmp ${f%:*} exit $?"
done
