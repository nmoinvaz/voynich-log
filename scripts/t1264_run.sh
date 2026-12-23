#!/bin/sh
# usage: t1264_run.sh OUTDIR; one process at a time, from the worktree root
out=$1
run() { nice -n 10 python3.14 -I -B scripts/t1264_recount.py "$out" "$@"; echo "$* rc=$?"; }
run exact
run boot
for r in ZL3b IT2a; do
  for c in 1 2 3 5 A-1; do run cell $r $c; done
  for g in A B; do run pooled $r $g; done
done
