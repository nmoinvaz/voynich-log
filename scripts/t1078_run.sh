#!/bin/sh
# T1078: run T530's scripts unchanged into results/t1078/replay. Usage: t1078_run.sh WORK
set -u
cd "$(dirname "$0")/.." || exit 1
W=$PWD
WORK=$1
REPO=$HOME/Source/voynich-research
BIBLES=$HOME/Source/voynich-log/dl/bible
DL=$HOME/Source/voynich-log/dl
OUT=$W/results/t1078/replay
mkdir -p "$OUT" "$WORK"
export PYTHONHASHSEED=0 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
# t530_edge_revisions.py reads OUTDIR/../t522/B_seed540
[ -e results/t1078/t522 ] || ln -s ../t522 results/t1078/t522

step() {
    name=$1
    log=$2
    shift 2
    start=$(date +%s)
    (cd "$REPO" && exec nice -n 10 python3.14 "$@") > "$log" 2>&1
    code=$?
    echo "$name exit $code $(($(date +%s) - start)) s: python3.14 $*" | sed "s|$W/||g; s|$WORK|WORK|g; s|$HOME|~|g" | tee -a results/t1078/steps.log
    [ $code -eq 0 ] || exit $code
}

step run "$OUT/t530.log" -P -s -B "$W/scripts/t530_edge_revisions.py" "$REPO" "$BIBLES" "$WORK" "$DL" "$OUT"
step report results/t1078/report.log -I -B "$W/scripts/t530_report.py" "$OUT"
step graph results/t1078/graph.log -I -B "$W/scripts/t530_graph.py" "$OUT"
