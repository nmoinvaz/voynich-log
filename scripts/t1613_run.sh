#!/bin/bash
# usage: scripts/t1613_run.sh DL OUT   (run from the worktree root)
set -u
DL=$1; OUT=$2
for ds in IT2a ZL3b; do
  nice -n 10 python3 -I -B scripts/t1613_ring_drift.py control "$DL" "$OUT" $ds > /dev/null; echo "control $ds exit $?"
done
for ds in IT2a ZL3b; do
  nice -n 10 python3 -I -B scripts/t1613_ring_drift.py score "$DL" "$OUT" $ds > /dev/null; echo "score $ds exit $?"
done
