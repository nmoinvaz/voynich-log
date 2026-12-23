#!/bin/sh
# Replay T505's three scripts unchanged into results/t1072/replay/t505. Usage: t1072_run.sh
W=$(cd "$(dirname "$0")/.." && pwd)
D=$HOME/Source/voynich-log/dl
R=$W/results/t1072/replay
OUT=$R/t505
PY="nice -n 10 python3.14 -I -B"
mkdir -p "$OUT"
[ -e "$R/t501" ] || ln -s ../../t501 "$R/t501"   # the scripts read T501 from OUTDIR/../t501

cd "$HOME/Source/voynich-research" || exit 1
$PY "$W/scripts/t505_word_chart.py" . "$D/bible" "$W/scripts" "$D" "$OUT" > "$OUT/t505.log" 2>&1
echo "t505_word_chart exit $?"

# t505_diag.py reads WT/results/t505, so give it a tree whose t505 is the replay
T=$(mktemp -d) && mkdir "$T/results"
ln -s "$W/scripts" "$T/scripts"; ln -s "$W/results/t501" "$T/results/t501"; ln -s "$OUT" "$T/results/t505"
$PY "$W/scripts/t505_diag.py" "$T" > "$OUT/t505_diag.log" 2>&1
echo "t505_diag exit $?"

$PY "$W/scripts/t505_graph.py" "$OUT" > "$R/t505_graph.stdout" 2>&1
echo "t505_graph exit $?"
