#!/bin/sh
# T1159: run T614's script unchanged into results/t1159/replay/. Usage: t1159_run.sh A|B|combine|score WORK
# Lane A: ctl1, plants 0-100. Lane B: plants 100-200. Two lanes at most, each one process at nice -n 10.
set -u
cd "$(dirname "$0")/.." || exit 1
lane=${1:?A|B|combine|score}
work=${2:?work directory}
dl=$HOME/Source/voynich-log/dl
repo=$HOME/Source/voynich-research
out=results/t1159/replay
mkdir -p "$out" "$work"
log=results/t1159/run_$lane.log
: > "$log"
py() { nice -n 10 python3.14 -I -B -u scripts/t614_practice_perm.py "$repo" "$dl/bible" "$work" "$dl" "$out" "$@"; }
run() {
    name=$1; shift
    start=$(date +%s)
    py "$@" > "$out/log_$name.txt"
    code=$?
    echo "$* exit $code, $(($(date +%s) - start)) s" >> "$log"
    return $code
}
case $lane in
A) run ctl1_ ctl1; for lo in 0 25 50 75; do run plant_$lo plant $lo $((lo + 25)); done ;;
B) for lo in 100 125 150 175; do run plant_$lo plant $lo $((lo + 25)); done ;;
combine) run combine_ combine ;;
score) run score_1 score 1 ;;
esac
exit 0
