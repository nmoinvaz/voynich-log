#!/bin/sh
# t1769_twice.sh SCRATCH: rerun gate, control and score under hash seed 1 and compare with results/t1769
cd "$(dirname "$0")/.." || exit 1
code=0
: > results/t1769/twice.exit
for m in gate control score; do
  sh scripts/t1769_run.sh "$m" "$1" 1
  echo "t1769.py $m PYTHONHASHSEED=1 exit $?" >> results/t1769/twice.exit
done
for f in gate.md gate.json control.md control.json score.md score.json; do
  cmp "results/t1769/$f" "$1/$f"; c=$?
  echo "cmp $f exit $c" >> results/t1769/twice.exit
  [ "$c" -eq 0 ] || code=1
done
exit $code
