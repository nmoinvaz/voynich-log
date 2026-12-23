#!/bin/bash
# T1253: rerun T378 unchanged. Run from the worktree root. Usage: t1253_run.sh OUTDIR
out=$1
work=$(mktemp -d)
repo=$HOME/Source/voynich-research dl=$HOME/Source/voynich-log/dl
mkdir -p "$out"
: > "$out/done.txt"
for t in zl:ZL3b-n it:IT2a-n; do
  tag=${t%%:*} name=${t#*:}
  nice -n 10 python3.14 -I -B scripts/t378_allographs.py "$repo" "$dl/bible" "$work" "$dl" \
    "voynich_20261028/data/$name.txt" "$out/t378_$name.md" > "$out/$tag.log" 2>&1
  echo "$tag exit $?" >> "$out/done.txt"
done
cat "$out/done.txt"
