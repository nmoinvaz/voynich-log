#!/usr/bin/env bash
# Remake every committed phase under another hash seed and compare. Usage: t1728_repeat.sh DL SCRATCH [SEED]
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1
scratch=$2
seed=${3:-1}
mkdir -p "$scratch"
status=0
for phase in cells control forecast score; do
  made=(results/t1728/"${phase}"_*.json)
  [ -e "${made[0]}" ] || continue
  bash scripts/t1728_phase.sh "$phase" "$dl" "$scratch" "$seed" || status=1
  for file in "${made[@]}"; do
    name=$(basename "$file")
    if cmp -s "$file" "$scratch/$name"; then
      echo "same $name"
    else
      echo "DIFFERS $name"
      status=1
    fi
  done
done
exit "$status"
