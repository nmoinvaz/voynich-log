#!/bin/sh
# Replays T450's committed script unchanged into results/t1137/replay. Run from the repo root: sh scripts/t1137_run.sh WORK
REPO=$HOME/Source/voynich-research DL=$HOME/Source/voynich-log/dl WORK=$1 OUT=results/t1137/replay
LOG=results/t1137/run.log
mkdir -p "$OUT" "$WORK" && : > "$LOG"

step() {  # phase, stderr file
    start=$(date +%s)
    nice -n 10 python3.14 -I -B -u scripts/t450_lull.py "$REPO" "$DL/bible" "$WORK" "$DL" "$OUT" "$1" >/dev/null 2>"$2"
    code=$?
    echo "$1 exit $code, $(($(date +%s) - start)) s" >> "$LOG"
    return $code
}

step controls "$WORK/controls.err" || exit 1
step A "$OUT/run_A.log" & a=$!
step B "$OUT/run_B.log" & b=$!
wait $a || exit 1
wait $b || exit 1
step report "$WORK/report.err"
