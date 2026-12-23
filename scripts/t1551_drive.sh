#!/bin/bash
# Fitted runs, repeat, hash-seed tests, then the blind repeat. Run from the worktree root.
cd "$(dirname "$0")/.." || exit 1
R=../../voynich-research; D=../../voynich-log/dl
FIT=(--set edge=expo --set greedy=1 --set rank=full --set stream=20261222 --set nmel_test=8)
run() { out=$1; shift; PYTHONHASHSEED=${HS:-0} python3 -B scripts/t1551_recount.py $R $D results/t1551/$out "$@" > results/t1551/$out.stdout.txt 2> results/t1551/$out.stderr.txt; echo "exit=$?" > results/t1551/$out.exit.txt; }
mkdir -p results/t1551
run run3 all "${FIT[@]}"
run run4 all "${FIT[@]}"
for h in 1 2 3 4; do
  d=results/t1551/run3_hs$h; mkdir -p $d; cp results/t1551/run3/{ref.json,stream.json,search.json} $d/
  HS=$h run run3_hs$h test "${FIT[@]}"
done
run run2 all
for h in 1 2 3 4; do
  d=results/t1551/run1_hs$h; mkdir -p $d; cp results/t1551/run1/{ref.json,stream.json,search.json} $d/
  HS=$h run run1_hs$h test
done
echo done > results/t1551/drive.exit.txt
