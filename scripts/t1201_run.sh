#!/bin/sh
# Run T562's scripts unchanged into results/t1201/replay. Usage: t1201_run.sh WORK SLOTDL [report]
set -u
cd "$(dirname "$0")/.." || exit 1
W=$PWD
WORK=$1
SLOTDL=$2
REPO=$HOME/Source/voynich-research
BIBLES=$HOME/Source/voynich-log/dl/bible
DL=$HOME/Source/voynich-log/dl
OUT=$W/results/t1201/replay
mkdir -p "$OUT" "$WORK/tmp"
export PYTHONHASHSEED=0 TMPDIR="$WORK/tmp" OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unset VOYNICH_APPROX
# the report appends OUTDIR/reading.md, a hand-written input
cp results/t562/reading.md "$OUT/reading.md"

step() {
    name=$1
    log=$2
    shift 2
    start=$(date +%s)
    (cd "$REPO" && exec nice -n 10 python3.14 -P -s -B "$@") > "$log" 2>&1
    code=$?
    echo "$name exit $code $(($(date +%s) - start)) s: python3.14 -P -s -B $*" |
        sed "s|$W/||g; s|$SLOTDL|SLOTDL|g; s|$WORK|WORK|g; s|$HOME|~|g" | tee -a results/t1201/steps.log
    [ $code -eq 0 ] || exit $code
}

[ "${3:-}" = report ] || step run "$OUT/run.log" "$W/scripts/t562_inner_lift_dose.py" "$REPO" "$BIBLES" "$WORK" "$DL" "$OUT" "$SLOTDL"
step report results/t1201/report.log "$W/scripts/t562_report.py" "$REPO" "$BIBLES" "$WORK" "$DL" "$OUT" "$SLOTDL"
