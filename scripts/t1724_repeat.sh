#!/usr/bin/env bash
# Remake every committed phase under another hash seed and compare. Usage: t1724_repeat.sh DL SCRATCH [SEED]
set -u
cd "$(dirname "$0")/.." || exit 1
dl=$1
scratch=$2
seed=${3:-1}
mkdir -p "$scratch"
status=0
for phase in cells forecast search below control score; do
  made=(results/t1724/"${phase}"_*.json)
  [ -e "${made[0]}" ] || continue
  bash scripts/t1724_phase.sh "$phase" "$dl" "$scratch" "$seed" || status=1
  for file in "${made[@]}"; do
    name=$(basename "$file")
    if cmp "$file" "$scratch/$name"; then
      echo "same $name"
    else
      echo "DIFFERS $name"
      status=1
    fi
  done
done
exit "$status"
