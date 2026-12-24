#!/bin/bash
# usage: t1744_repeat.sh DL OUT SCRATCH   (OUT holds the first run; SCRATCH is a new empty folder)
dl=$1; out=$2; scratch=$3
pairs=results/t1679/t1639_pairs.md; table=results/t442/t442b_tables.json
for s in 0 1 2 3 4; do
  d=$scratch/h$s; mkdir -p "$d"
  phases="align control calibration score nullse"
  [ "$s" = 0 ] && phases="$phases forecast"
  for ph in $phases; do
    nice -n 10 env PYTHONHASHSEED=$s python3 -B scripts/t1744_run.py $ph "$dl" "$d" $pairs $table >/dev/null
    echo "seed $s $ph exit $?"
  done
  for f in "$d"/*.json; do cmp "$f" "$out/$(basename "$f")" && echo "seed $s $(basename "$f") identical"; done
done
