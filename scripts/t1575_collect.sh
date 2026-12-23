#!/bin/bash
# Usage: t1575_collect.sh RUN1 RUN2   (copy RUN1's outputs into results/t1575 and compare the two runs)
set -eu
cd "$(dirname "$0")/.."
r1=$1
r2=$2
res=results/t1575
mkdir -p "$res"
cp -R "$r1/fg" "$r1/zl" "$r1/cd" "$r1/score_fg" "$r1/score_gc" "$r1/table" "$r1/seeds" "$r1/mapcheck.json" "$res/"
grep -rl -- "$HOME" "$res" | while IFS= read -r f; do gsed -i "s|$HOME|~|g" "$f"; done

{
  echo "Run 1 against run 2, every file but runs.log (job times):"
  (cd "$r1" && find fg zl cd seeds score_fg score_gc table mapcheck.json -type f ! -name runs.log | LC_ALL=C sort) |
    while IFS= read -r f; do
      if cmp -s "$r1/$f" "$r2/$f"; then echo "same    $f"; else echo "DIFFERS $f"; fi
    done
  echo
  echo "Stored T646 scorer output (results/t646) against this run's score_gc:"
  for f in scores.json scores.md table.md; do
    if cmp -s "results/t646/$f" "$r1/score_gc/$f"; then echo "same    $f"; else echo "DIFFERS $f"; fi
  done
} >"$res/compare.txt"
grep -c '^same' "$res/compare.txt"
grep DIFFERS "$res/compare.txt" || true
