#!/usr/bin/env bash
# Compare checks 1 and 2 of two runs byte for byte. Run from the worktree root after t1800_check2.sh.
set -u
first=$PWD/results/t1800
again=$PWD/solver_obj/target/t1800_rerun
cd "$first" || exit 1
compared=0 different=0
for f in check1.json check2.json check1/*.out check2/*.out; do
  compared=$((compared + 1))
  cmp "$f" "$again/$f" || different=$((different + 1))
done
echo "compared $compared files, $different differ"
[ "$different" -eq 0 ]
