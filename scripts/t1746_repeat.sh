#!/usr/bin/env bash
# Remake every committed output and compare: all under hash seed 1, cells, control and score also
# under 2-4. Usage: t1746_repeat.sh DL SCRATCH
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1
scratch=$2
status=0
for seed in 1 2 3 4; do
  out=$scratch/seed$seed
  mkdir -p "$out"
  phases="cells control score"
  [ "$seed" -eq 1 ] && phases="cells size forecast search control score"
  for phase in $phases; do
    made=(results/t1746/"${phase}"_*.json)
    [ -e "${made[0]}" ] || continue
    # seeds 2-4 skip the costly gates, so take them from the committed run
    [ "$seed" -ne 1 ] && [ "$phase" = control ] && cp results/t1746/size_*.json results/t1746/forecast_*.json "$out/"
    bash scripts/t1746_phase.sh "$phase" "$dl" "$out" "$seed" || status=1
    for file in "${made[@]}"; do
      name=$(basename "$file")
      if cmp "$file" "$out/$name"; then
        echo "seed $seed same $name"
      else
        echo "seed $seed DIFFERS $name"
        status=1
      fi
    done
  done
done
for file in IT2a GC2a; do
  env PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s scripts/t1746_half.py "$file" "$dl" --out "$scratch/seed1"
  echo "seed 1 half $file exit $?"
  if cmp "results/t1746/half_$file.json" "$scratch/seed1/half_$file.json"; then
    echo "seed 1 same half_$file.json"
  else
    echo "seed 1 DIFFERS half_$file.json"
    status=1
  fi
done
echo "repeat status $status"
exit "$status"
