#!/usr/bin/env bash
# T1124: replay T460 unchanged into results/t1124/replay/. Usage: t1124_run.sh WT
set -u
WT=$1; S=$WT/scripts; O=$WT/results/t1124/replay
R=$HOME/Source/voynich-research; DL=$HOME/Source/voynich-log/dl
SCR=${SCRATCH:?}; IN=$SCR/inputs
mkdir -p "$O/graph_wt/results/t460" "$O/graph_wt/results/t456" "$IN" "$SCR/work"
PY="nice -n 10 python3.14 -I -B"
step() { local n=$1; shift; "$@"; echo "$n exit=$?" >> "$O/exit_codes.txt"; }
: > "$O/exit_codes.txt"
step study $PY "$S/t460_h2.py" "$R" "$DL/bible" "$SCR/work" "$DL" study "$O/h2.md" > "$O/study.log" 2>&1
cp "$WT/results/t456/gates.md" "$O/graph_wt/results/t456/gates.md"; cp "$O/h2.json" "$O/graph_wt/results/t460/h2.json"
step graph $PY "$S/t460_graph.py" "$O/graph_wt" > "$O/graph.log" 2>&1
step inputs $PY "$S/t1124_inputs.py" "$R" "$DL/bible" "$SCR/work" "$DL" "$IN" > "$O/inputs.log" 2>&1
step score $PY "$S/t460_h2.py" "$R" "$DL/bible" "$SCR/work" "$DL" score "$IN/naibbe.lines.jsonl" "$IN/timm.lines.jsonl" > "$O/score.md" 2> "$O/score.err"
