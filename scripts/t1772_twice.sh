#!/bin/sh
# t1772_twice.sh SCRATCH: rerun gate, control and score under hash seed 1 and compare with results/t1772
cd "$(dirname "$0")/.." || exit 1
code=0
: > results/t1772/twice.exit
for m in gate control score; do
  sh scripts/t1772_run.sh "$m" "$1/out" "$1/parts" 1
  c=$?
  echo "t1772_run.sh $m PYTHONHASHSEED=1 exit $c" >> results/t1772/twice.exit
  [ "$c" -eq 0 ] || code=1
done
for f in gate.md gate.json control.md control.json score.md score.json; do
  cmp "results/t1772/$f" "$1/out/$f"; c=$?
  echo "cmp $f exit $c" >> results/t1772/twice.exit
  [ "$c" -eq 0 ] || code=1
done
exit $code
