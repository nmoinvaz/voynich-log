#!/bin/sh
# Usage: t1606_repeat.sh DL WORK_DIR   Reruns both controls under another hash seed and compares.
dl=$1 work=$2
here=$(cd "$(dirname "$0")" && pwd)
kept=$here/../results/t1606
for stage in pos neg; do
  sh "$here/t1606_run.sh" "$stage" "$dl" "$work/out" 1 "$work/log" || exit 1
done
status=0
for f in pos_GC2a pos_ZL3b neg_GC2a neg_ZL3b; do
  for ext in json txt; do
    if cmp "$kept/$f.$ext" "$work/out/$f.$ext"; then echo "identical $f.$ext"; else status=1; fi
  done
done
exit $status
