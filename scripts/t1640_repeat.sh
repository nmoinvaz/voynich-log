#!/usr/bin/env bash
# usage: t1640_repeat.sh DL OUT PYTHON
# Remakes pairs, control, score and posthoc under PYTHONHASHSEED=4, and score under 1 to 3, and compares with results/t1640.
export PATH="/usr/bin:$PATH"
cd "$(dirname "$0")/.." || exit 1
mkdir -p "$2"
{
  for step in pairs control score; do
    PYTHONHASHSEED=4 "$3" -B -s scripts/t1640.py "$step" "$1" --out "$2"
    echo "$step seed 4 exit $?"
  done
  for name in pairs control score; do
    for ext in json md; do
      cmp "results/t1640/$name.$ext" "$2/$name.$ext"
      echo "cmp $name.$ext seed 4 exit $?"
    done
  done
  for seed in 1 2 3; do
    PYTHONHASHSEED=$seed "$3" -B -s scripts/t1640.py score "$1" --out "$2"
    echo "score seed $seed exit $?"
    for ext in json md; do
      cmp "results/t1640/score.$ext" "$2/score.$ext"
      echo "cmp score.$ext seed $seed exit $?"
    done
  done
  PYTHONHASHSEED=4 "$3" -B -s scripts/t1640_posthoc.py "$1" "$2"
  echo "posthoc seed 4 exit $?"
  for ext in json md; do
    cmp "results/t1640/posthoc.$ext" "$2/posthoc.$ext"
    echo "cmp posthoc.$ext seed 4 exit $?"
  done
  echo done
} > "$2.log" 2>&1
