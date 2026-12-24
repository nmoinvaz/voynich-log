#!/bin/zsh
# Usage: t1790_run.sh gate|score. Runs the step twice and compares the outputs byte for byte.
set -eu
cd "${0:A:h}/.."
step=$1
out=results/t1790
# --diff-filter=a ignores files added since the pinned commit that match a glob
git diff --diff-filter=a --quiet ceaec744 -- 'scripts/t1783_*' 'scripts/t1776_explore*.py' scripts/t1768_lib.py scripts/t328_gap_junction.py
git diff --quiet fa61076e -- scripts/t1785.py results/t1785
tmp=$(mktemp -d)
for k in 1 2; do
  if [[ $step == score ]]; then
    nice -n 10 python3.14 -I -B scripts/t1790.py score $tmp/score$k.json > $tmp/$step$k.md
  else
    nice -n 10 python3.14 -I -B scripts/t1790.py gate > $tmp/$step$k.md
  fi
  echo "run $k exit $?"
done
cmp $tmp/${step}1.md $tmp/${step}2.md
cp $tmp/${step}1.md $out/$step.md
if [[ $step == score ]]; then
  cmp $tmp/score1.json $tmp/score2.json
  cp $tmp/score1.json $out/score.json
fi
echo "cmp exit 0"
tail -1 $out/$step.md
