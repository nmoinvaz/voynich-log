#!/bin/bash
# Usage, from the worktree root: bash scripts/t1237_run.sh SCRATCH
set -u
scratch=$1
repo=$PWD
out=results/t1237/replay
mkdir -p "$out" "$scratch/scope" "$scratch/commit"

head -n 895 findings.csv > "$scratch/scope/findings.csv"
cp tasks.csv "$scratch/scope/"
ln -sfn "$repo/results" "$scratch/scope/results"
git archive 283a1136 findings.csv tasks.csv results | tar -x -C "$scratch/commit"

: > results/t1237/run.log
run() {
  local arm=$1 root=$2
  echo "\$ python3.14 -I -B scripts/t804_audit.py $arm $out/$arm" >> results/t1237/run.log
  python3.14 -I -B scripts/t804_audit.py "$root" "$out/$arm" 2>&1 |
    sed "s|$HOME|~|g" >> results/t1237/run.log
  echo "exit ${PIPESTATUS[0]}" >> results/t1237/run.log
}
run current .
run scope "$scratch/scope"
run commit "$scratch/commit"
cat results/t1237/run.log
