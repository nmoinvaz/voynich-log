#!/bin/sh
# t1015_run.sh OUT SCRATCH: replay T566 into OUT (a folder named t566), run from the worktree root
OUT=$1
SCRATCH=$2
mkdir -p "$OUT" "$SCRATCH/work" "$SCRATCH/rep/t566"
D=$HOME/Source/voynich-log/dl
export PYTHONHASHSEED=0
for stage in controls grid recover verdict; do
  nice -n 10 perl -e 'alarm shift; exec @ARGV' 1800 python3 -P -s -B scripts/t1015_one_worker.py scripts/t566_redrawn_chart.py \
    "$HOME/Source/voynich-research" "$D/bible" "$SCRATCH/work" "$D" "$OUT" "$D" $stage >> "$OUT/run.log" 2>&1
  e=$?; echo "$stage exit $e"; [ $e -eq 0 ] || exit $e
  echo "done $stage" >> "$OUT/run.log"
done
# the report reads ../t535 and ../t565 beside its folder, so it runs on a copy
cp "$OUT"/*.json "$SCRATCH/rep/t566/"
ln -sfn "$PWD/results/t535" "$SCRATCH/rep/t535"
ln -sfn "$PWD/results/t565" "$SCRATCH/rep/t565"
nice -n 10 python3 -P -s -B scripts/t566_report.py "$SCRATCH/rep/t566" "$HOME/Source/voynich-research" "$D/bible" "$D" > "$SCRATCH/report.out" 2>&1
e=$?; echo "report exit $e"; [ $e -eq 0 ] || exit $e
cp "$SCRATCH/rep/t566/t566.md" "$SCRATCH/rep/t566/t566.svg" "$SCRATCH/rep/t566/hidden.json" "$OUT/"
