#!/bin/sh
# Run T553's scripts unchanged into results/t1083/replay. Usage: t1083_run.sh WORK SLOTDL
set -u
cd "$(dirname "$0")/.." || exit 1
W=$PWD
WORK=$1
SLOTDL=$2
REPO=$HOME/Source/voynich-research
BIBLES=$HOME/Source/voynich-log/dl/bible
DL=$HOME/Source/voynich-log/dl
OUT=$W/results/t1083/replay
mkdir -p "$OUT" "$WORK"
export PYTHONHASHSEED=0 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unset VOYNICH_APPROX
# t553_report.py reads OUTDIR/../t535/t535.json
[ -e results/t1083/t535 ] || ln -s ../t535 results/t1083/t535

step() {
    name=$1
    log=$2
    shift 2
    start=$(date +%s)
    (cd "$REPO" && exec nice -n 10 python3.14 -P -s -B "$@") > "$log" 2>&1
    code=$?
    echo "$name exit $code $(($(date +%s) - start)) s: python3.14 -P -s -B $*" |
        sed "s|$W/||g; s|$SLOTDL|SLOTDL|g; s|$WORK|WORK|g; s|$HOME|~|g" | tee -a results/t1083/steps.log
    [ $code -eq 0 ] || exit $code
}

step run "$OUT/run.log" "$W/scripts/t553_h2_revisions.py" "$REPO" "$BIBLES" "$WORK" "$DL" "$OUT" "$SLOTDL"
step report results/t1083/report.log "$W/scripts/t553_report.py" "$REPO" "$BIBLES" "$WORK" "$DL" "$OUT"
step explore results/t1083/explore.log "$W/scripts/t553_explore.py" "$REPO" "$BIBLES" "$WORK" "$DL" "$OUT" "$SLOTDL"
