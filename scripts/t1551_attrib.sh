#!/bin/bash
# Which convention separates the blind and fitted test columns: published settings, one switch at a time.
cd "$(dirname "$0")/.." || exit 1
R=../../voynich-research; D=../../voynich-log/dl
while [ ! -f results/t1551/drive.exit.txt ]; do sleep 30; done
for a in "expo 30" "redraw 8"; do
  set -- $a; d=results/t1551/attr_$1_nmel$2; mkdir -p $d; cp results/t1551/run3/{ref.json,stream.json,search.json} $d/
  PYTHONHASHSEED=0 python3 -B scripts/t1551_recount.py $R $D $d test --set edge=$1 --set nmel_test=$2 > $d.stdout.txt 2> $d.stderr.txt; echo "exit=$?" > $d.exit.txt
done
echo done > results/t1551/attrib.exit.txt
