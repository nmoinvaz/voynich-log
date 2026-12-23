#!/bin/sh
# Replay T550 unchanged into results/t1155/replay. Usage: t1155_run.sh SCRATCH
cd "$(dirname "$0")/.." || exit 1
W=$PWD
S=$1
D=$HOME/Source/voynich-log/dl
REPO=$HOME/Source/voynich-research
OUT=$W/results/t1155/replay
mkdir -p "$OUT" "$S/work"
export PYTHONHASHSEED=0 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unset VOYNICH_APPROX

step() {
    name=$1
    log=$2
    shift 2
    start=$(date +%s)
    (cd "$REPO" && exec nice -n 10 perl -e 'alarm shift; exec @ARGV' 5400 python3.14 -P -s -B "$@") > "$log" 2>&1
    code=$?
    echo "$name exit $code $(($(date +%s) - start)) s" | tee -a "$W/results/t1155/steps.log"
}

: > "$OUT/run.log"
for stage in controls grid recover; do
    echo "== $stage" >> "$OUT/run.log"
    step "$stage" "$S/$stage.out" "$W/scripts/t1155_one_worker.py" "$W/scripts/t550_budget.py" \
        "$REPO" "$D/bible" "$S/work" "$D" "$OUT" "$D" "$stage"
    cat "$S/$stage.out" >> "$OUT/run.log"
    # recover stops with control-failed (exit 1) in the logged run
    [ $code -eq 0 ] || [ "$stage" = recover ] || exit $code
done
step report "$S/report.out" "$W/scripts/t550_report.py" "$OUT"
[ $code -eq 0 ] || { cat "$S/report.out"; exit $code; }
