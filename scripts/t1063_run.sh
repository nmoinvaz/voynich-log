#!/bin/sh
# T1063: run T458's scripts unchanged. Usage: t1063_run.sh DL
set -u
cd "$(dirname "$0")/.." || exit 1
DL=$1
REPO=$HOME/Source/voynich-research
BIBLES=$HOME/Source/voynich-log/dl/bible
OUT=results/t1063/replay
LOG=results/t1063/logs
WORK=$(mktemp -d)
mkdir -p "$OUT" "$LOG"
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1

step() {
    name=$1
    shift
    start=$(date +%s)
    nice -n 10 uv run -q --no-project --python 3.14 --with numpy==2.5.5 --with scikit-learn==1.10.0 \
        --with scipy==1.18.1 python -I -B "$@" > "$LOG/$name.log" 2>&1
    code=$?
    echo "$name exit $code $(($(date +%s) - start)) s: $*" | sed "s|$HOME|~|g; s|$DL|DL|g; s|$WORK|WORK|g" | tee -a "$LOG/steps.log"
    [ $code -eq 0 ] || exit $code
}

step selfcite scripts/t458_selfcite.py "$REPO" "$BIBLES" "$WORK" "$DL" "$OUT"
step signatures scripts/t458_signatures.py "$REPO" "$BIBLES" "$WORK" "$DL" "$OUT"
for s in measure controls selfcite voynich; do
    step "classifier_$s" scripts/t458_classifier.py "$REPO" "$BIBLES" "$WORK" "$DL" "$OUT" "$s"
done
step report scripts/t458_report.py "$OUT"
