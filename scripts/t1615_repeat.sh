#!/usr/bin/env bash
# usage: t1615_repeat.sh DL OUT PYTHON
# Remakes pairs, control and score under PYTHONHASHSEED=4 into OUT and compares them with results/t1615.
export PATH="/usr/bin:$PATH" PYTHONHASHSEED=4
cd "$(dirname "$0")/.." || exit 1
{
  for step in pairs control score; do
    "$3" -B -s scripts/t1615.py "$step" "$1" --out "$2"
    echo "$step exit $?"
  done
  for name in pairs control score; do
    for ext in json md; do
      cmp "results/t1615/$name.$ext" "$2/$name.$ext"
      echo "cmp $name.$ext exit $?"
    done
  done
  echo done
} > "$2.log" 2>&1
