#!/bin/sh
# Run from the worktree root. T631's commands, with python3.14 and outputs under results/t1163/replay.
REPO="$HOME/Source/voynich-research"
DL="$HOME/Source/voynich-log/dl"
OUT=results/t1163/replay

step() {
    name=$1
    shift
    start=$(date +%s)
    nice -n 10 python3.14 -I -B "$@" > "$OUT/$name.md" 2> "$OUT/$name.err"
    code=$?
    echo "$name exit $code seconds $(($(date +%s) - start))" | tee -a "$OUT/run.log"
}

: > "$OUT/run.log"
step end scripts/t631_forms.py "$REPO" "$DL/bible" scripts "$DL" --end
step drop_plant scripts/t631_forms.py "$REPO" "$DL/bible" scripts "$DL" --mutate=drop-plant
step t631 scripts/t631_forms.py "$REPO" "$DL/bible" scripts "$DL"
step diagnosis scripts/t631_diagnose.py "$REPO" "$DL/bible" scripts "$DL"
