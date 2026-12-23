#!/bin/sh
# Usage: t1045_run.sh OUTDIR   (run from the worktree root)
set -u
out=$1
repo=$HOME/Source/voynich-research
dl=$HOME/Source/voynich-log/dl
work=/private/tmp/claude-501/t1045/work
mkdir -p "$out" "$work"
: > "$out/done.txt"
py() { nice -n 10 uv run -q --no-project --with numpy python -I -B "$@"; }
for p in zl:ZL3b-n it:IT2a-n; do
  k=${p%:*}; t=${p#*:}
  py scripts/t379_lead_in.py "$repo" "$dl/bible" "$work" "$dl" "voynich_20261028/data/$t.txt" "$out/t379_$t.md" > "$out/$k.log" 2>&1
  echo "$k exit $?" >> "$out/done.txt"
done
for t in ZL3b-n IT2a-n; do
  py scripts/t1045_lenmatch.py "$repo" "$dl/bible" "$work" "$dl" "voynich_20261028/data/$t.txt" > "$out/lenmatch_$t.txt" 2>&1
  echo "lenmatch $t exit $?" >> "$out/done.txt"
done
