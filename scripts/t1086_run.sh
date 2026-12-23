#!/bin/sh
# t1086_run.sh WORK: replay T576 into results/t1086/replay/t576
cd "$(dirname "$0")/.." || exit 1
W=${1:?usage: t1086_run.sh WORK}
B=$PWD/results/t1086/replay
OUT=$B/t576
mkdir -p "$OUT" "$W"
[ -e "$B/t571" ] || ln -s "$PWD/results/t571" "$B/t571"
export PYTHONHASHSEED=0 OMP_NUM_THREADS=1
R=$HOME/Source/voynich-research DL=$HOME/Source/voynich-log/dl
step() {
    name=$1; log=$2; shift 2
    start=$(date +%s)
    nice -n 10 python3.14 -P -s -B "$@" > "$log" 2>&1
    e=$?; echo "$name exit $e seconds $(($(date +%s) - start))" | tee -a "$B/steps.log"
    [ $e -eq 0 ] || exit $e
}
step t576_open_concentration.py "$OUT/run.log" scripts/t576_open_concentration.py "$R" "$DL/bible" "$W" "$DL" "$OUT" "$DL"
step t576_report.py "$W/report.log" scripts/t576_report.py "$OUT" "$R" "$DL/bible" "$DL"
