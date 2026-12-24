#!/bin/bash
# usage: t1730_repeat.sh DL SCRATCH   (SCRATCH empty folder)
DL=$1; S=$2; R=results/t1730
for seed in 0 1 2 3 4; do
  mkdir -p $S/s$seed
  for f in IT2a GC2a; do
    for c in cells loadercheck; do PYTHONHASHSEED=$seed nice -n 10 python3 -B scripts/t1730.py $c $f $DL $S/s$seed >/dev/null || echo "EXIT FAIL $seed $c $f"; done
    cmp $R/cells_$f.json $S/s$seed/cells_$f.json && cmp $R/loadercheck_$f.json $S/s$seed/loadercheck_$f.json && echo "seed $seed $f cells+loadercheck identical"
  done
done
mkdir -p $S/r1
for f in IT2a GC2a; do
  for c in calibration control score; do PYTHONHASHSEED=1 nice -n 10 python3 -B scripts/t1730.py $c $f $DL $S/r1 >/dev/null; echo "exit $? $c $f"; cmp $R/${c}_$f.json $S/r1/${c}_$f.json && echo "identical $c $f"; done
done
PYTHONHASHSEED=2 nice -n 10 python3 -B scripts/t1730.py forecast IT2a $DL $S/r1 >/dev/null; echo "exit $? forecast IT2a"; cmp $R/forecast_IT2a.json $S/r1/forecast_IT2a.json && echo "identical forecast IT2a"
