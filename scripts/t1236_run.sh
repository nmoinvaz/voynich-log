#!/bin/sh
# Build a scratch root for scripts/t803_audit.py and run it there, unchanged.
# usage: sh scripts/t1236_run.sh <arm: current|f894|b02a3d4a|b02a3d4a-f894> <new scratch dir>   (from the repo root)
set -eu
arm=$1
dest=$2
repo=$(pwd)
mkdir "$dest"
mkdir "$dest/root" "$dest/root/results"
if [ "${arm%-f894}" = b02a3d4a ]; then
  # findings, results and scripts as committed with T803's results, without its own folder
  git archive b02a3d4a findings.csv tasks.csv results scripts ':(exclude)results/t803' | tar -x -C "$dest/root"
  if [ "$arm" = b02a3d4a-f894 ]; then
    mv "$dest/root/findings.csv" "$dest/findings.full.csv"
    python3 -I -B "$repo/scripts/t1236_cut.py" "$dest/findings.full.csv" F894 "$dest/root/findings.csv"
  fi
else
  for d in "$repo"/results/*; do
    [ "$(basename "$d")" = t803 ] || ln -s "$d" "$dest/root/results/"
  done
  ln -s "$repo/scripts" "$dest/root/scripts"
  ln -s "$repo/tasks.csv" "$dest/root/tasks.csv"
  if [ "$arm" = f894 ]; then
    python3 -I -B "$repo/scripts/t1236_cut.py" "$repo/findings.csv" F894 "$dest/root/findings.csv"
  else
    cp "$repo/findings.csv" "$dest/root/findings.csv"
  fi
fi
exec nice -n 10 perl -e 'alarm 600; exec @ARGV' uv run -q --no-project python -I -B "$repo/scripts/t803_audit.py" "$dest/root"
