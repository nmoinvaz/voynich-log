#!/bin/bash
# T1821 part A repeat. From the worktree root: t1821_transfer_repeat.sh SCRATCH
# 1. control, fit and score again into SCRATCH/again, byte-compared with results/t1821.
# 2. score alone with PYTHONHASHSEED 1 to 4 on the kept fit files, byte-compared with results/t1821/transfer.json.
set -u
here=$(cd "$(dirname "$0")" && pwd)
kept=$here/../results/t1821
again=$1/again
bad=0
for p in control fit score; do
  "$here/t1821_transfer.sh" "$p" "$again" 0 >/dev/null 2>&1
  echo "t1821_transfer.sh $p (repeat): exit $?"
done
n=0
for f in $(cd "$kept" && ls transfer.json apply/*.json apply/*.jsonl apply/*.txt apply/states/*.txt); do
  n=$((n + 1))
  cmp -s "$kept/$f" "$again/$f" || { echo "differs: $f"; bad=1; }
done
echo "compared $n files: $([ $bad = 0 ] && echo all byte-identical || echo DIFFERENCES)"
for k in 1 2 3 4; do
  hs=$1/hash$k
  mkdir -p "$hs/apply"
  cp -R "$kept/apply/states" "$kept/apply/fit.jsonl" "$kept/apply/control.json" "$hs/apply/"
  "$here/t1821_transfer.sh" score "$hs" "$k" >/dev/null 2>&1
  cmp -s "$kept/transfer.json" "$hs/transfer.json" && cmp -s "$kept/apply/units.json" "$hs/apply/units.json" && echo "PYTHONHASHSEED $k: identical" || { echo "PYTHONHASHSEED $k: DIFFERS"; bad=1; }
done
exit $bad
