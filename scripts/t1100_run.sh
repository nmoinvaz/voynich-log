#!/bin/sh
# Replay T719's committed scripts into results/t1100/replay/t719, two processes at most.
cd "$(dirname "$0")/.." || exit 1
W=${1:?usage: t1100_run.sh WORKDIR}
B=${B:-$PWD/results/t1100/replay}
: "${PY:=python3.14 -I -B}"
OUT=$B/t719
mkdir -p "$OUT/logs" "$W"
# t719_expect.py reads RESULTS_DIR/../t690
[ -e "$B/t690" ] || ln -s "$PWD/results/t690" "$B/t690"
export OMP_NUM_THREADS=1 B W PY
export R=$HOME/Source/voynich-research DL=$HOME/Source/voynich-log/dl OUT

step() {  # step LOGNAME SCRIPT ARGS...
    name=$1; shift
    start=$(date +%s)
    nice -n 10 $PY "$@" > "$OUT/logs/$name.log" 2> "$W/$name.err"
    e=$?
    echo "$name exit $e seconds $(($(date +%s) - start))" | tee -a "$B/steps.log"
    [ $e -eq 0 ] || { cat "$W/$name.err"; exit 1; }
}
halves() {  # halves LOGNAME MODE ARGS...
    name=$1; shift
    step "$name" scripts/t719_halves.py "$R" "$DL/bible" "$W" "$DL" "$OUT" "$@"
}
if [ "$2" = one ]; then shift 2; halves "$@"; exit; fi

both() { xargs -P 2 -I {} sh -c 'sh scripts/t1100_run.sh "$W" one {}'; }

halves repro repro
for rd in ZL3b IT2a; do for l in A B; do for h in mi same; do
    echo "calib-$rd-$l-$h calib $rd $l $h"
done; done; done | both || exit 1
step expect scripts/t719_expect.py "$OUT"
for rd in ZL3b IT2a; do for c in 1 2 3 5,A-1; do echo "gate-$rd-$c gate $rd $c"; done; done | both || exit 1
for rd in ZL3b IT2a; do echo "score-$rd score $rd 1,2,3,5,A-1"; done | both || exit 1
for rd in ZL3b IT2a; do echo "boot-$rd boot $rd"; done | both || exit 1
halves report report
step graph scripts/t719_graph.py "$OUT"
