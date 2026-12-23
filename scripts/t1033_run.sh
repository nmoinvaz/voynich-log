#!/bin/sh
# Replay T377 unchanged into results/t1033/replay/.
cd "$(dirname "$0")/.." || exit 1
W=/private/tmp/claude-501/t1033-work; O=results/t1033/replay; mkdir -p "$W" "$O"
: > "$O/done.txt"
for p in zl:ZL3b it:IT2a; do
  k=${p%:*}; t=${p#*:}
  gtimeout 4h nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t377_paragraph_end_forms.py \
    "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" "$W" "$HOME/Source/voynich-log/dl" \
    "voynich_20261028/data/$t-n.txt" "$O/t377_$t-n.md" > "$O/$k.log" 2>&1
  echo "$k exit $?" >> "$O/done.txt"
done
