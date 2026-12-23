#!/bin/bash
# Replay-mode runs with one convention changed at a time. Usage: t1467_toggles.sh DL OUT
DL=$1; OUT=$2
run() { name=$1; shift; python3 -I -B scripts/t1467_recount.py "$DL" "$OUT/$name" --mode replay "$@" || echo "exit $? $name"; }
run brace_delete --set brace=delete
run alpha_1 --set alpha=1
run keep_plants_in_model --set leaveout=0
run pct_linear --set pct=lin
run tilde_split --set tilde=split
