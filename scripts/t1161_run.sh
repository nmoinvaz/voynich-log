#!/bin/bash
# T1161. The three runs of plan.md, one at a time, with exit codes and seconds.
set -u
cd "$(dirname "$0")/.." || exit 1
A=("$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" scripts "$HOME/Source/voynich-log/dl")
R=results/t1161/replay
: > "$R/run.log"

run() {
    local name=$1 out=$2 err=$3 start=$SECONDS
    shift 3
    nice -n 10 python3.14 -I -B scripts/t623_labels.py "${A[@]}" "$@" > "$R/$out" 2> "$R/$err"
    echo "$name exit=$? seconds=$((SECONDS - start))" >> "$R/run.log"
}

run first t623.md t623.stderr
run rerun t623.rerun.md t623.rerun.stderr
run no-plant mutate.stdout mutate.stderr --mutate=no-plant
