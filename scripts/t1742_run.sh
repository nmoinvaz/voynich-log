#!/bin/bash
# usage: t1742_run.sh DL OUT   (run from the worktree root; DL holds ivtff/ and dioscorides/)
set -e
DL=$1; OUT=$2; S=scripts
mkdir -p "$OUT"
nice -n 10 python3 -B $S/t1742_controls.py "$OUT/controls"; echo "controls exit $?"
for seed in 0 1 2 3 4; do
  d="$OUT/seed$seed"; mkdir -p "$d"
  for l in del keep; do
    for sc in bound own; do
      PYTHONHASHSEED=$seed nice -n 10 python3 -B $S/t1742_reviewed.py "$DL/ivtff" "$d/${l}_$sc.json" $l $sc > "$d/${l}_$sc.txt"
    done
    PYTHONHASHSEED=$seed nice -n 10 python3 -B $S/t1742_part2.py "$DL/ivtff" "$DL" $l "$d/part2_$l.md" > /dev/null
  done
done
for seed in 1 2 3 4; do diff -r "$OUT/seed0" "$OUT/seed$seed" > /dev/null && echo "seed $seed identical to seed 0"; done
nice -n 10 python3 -B $S/t1742_checks.py "$OUT/seed0" "$OUT/checks.csv"
