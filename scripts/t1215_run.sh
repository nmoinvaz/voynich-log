#!/bin/sh
# Runs T742's phases unchanged into results/t1215/replay, then the patched graph script.
set -u
WT=$(cd "$(dirname "$0")/.." && pwd)
DL=$HOME/Source/voynich-log/dl
OUT=$WT/results/t1215/replay
PY="nice -n 10 uv run -q --no-project --python $HOME/.local/bin/python3.14 --with numpy python -I -B -u"
mkdir -p "$OUT"
cp "$WT/results/t742/plan.md" "$OUT/plan.md"
: > "$OUT/exit_codes.tsv"
cd "$HOME/Source/voynich-research" || exit 1

step() {
    name=$1
    shift
    start=$(date +%s)
    $PY "$@" > "$OUT/$name.log" 2>&1
    rc=$?
    printf '%s\t%s\t%s\n' "$name" "$rc" "$(($(date +%s) - start))" >> "$OUT/exit_codes.tsv"
    [ "$rc" -eq 0 ] || exit "$rc"
}

for phase in fixture pre freeze score report; do
    step "$phase" "$WT/scripts/t742_pairs.py" . "$DL/bible" "$WT/scripts" "$DL" "$OUT" "$phase"
done
step graph "$WT/scripts/t1215_graph.py"
