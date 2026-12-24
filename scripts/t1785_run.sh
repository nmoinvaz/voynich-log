#!/bin/zsh
# Usage: t1785_run.sh gate|score. Runs the step twice and compares the outputs byte for byte.
set -eu
cd "${0:A:h}/.."
step=$1
out=results/t1785
git diff --quiet ceaec744 -- 'scripts/t1783_*' 'scripts/t1776_explore*.py' scripts/t1768_lib.py scripts/t328_gap_junction.py
tmp=$(mktemp -d)
for k in 1 2; do
  if [[ $step == score ]]; then
    nice -n 10 python3.14 -I -B scripts/t1785.py score $tmp/score$k.json > $tmp/$step$k.md
  else
    nice -n 10 python3.14 -I -B scripts/t1785.py gate > $tmp/$step$k.md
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
