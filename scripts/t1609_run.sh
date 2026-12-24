#!/bin/sh
# usage: scripts/t1609_run.sh SCRATCH_DIR
set -eu
cd "$(dirname "$0")/.."
zl="$HOME/Source/voynich-log/dl/ivtff/ZL3b-n.txt"
latin="$HOME/Source/voynich-research/research/2026-11-18-opcheor-paralleles/latin"
for run in 1 2; do
  mkdir -p "$1/run$run"
  nice -n 10 python3.14 -I -B scripts/t1609_judge.py "$zl" "$latin" . "$1/run$run" > "$1/run$run.log"
  echo "run $run exit 0" >&2
done
for f in result.json checks.csv unstated.csv; do
  cmp "$1/run1/$f" "$1/run2/$f"
  cp "$1/run1/$f" "results/t1609/$f"
done
cmp "$1/run1.log" "$1/run2.log"
cp "$1/run1.log" results/t1609/run.log
echo "cmp exit 0" >&2
