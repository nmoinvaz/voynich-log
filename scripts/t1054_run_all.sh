#!/bin/bash
# Usage: t1054_run_all.sh  (run from ~/Source/voynich-research) replays T478 into results/t1054/replay
R=$(cd "$(dirname "$0")/.." && pwd); O=$R/results/t1054/replay; S=$R/scripts; mkdir -p $O/logs
step() { local name=$1; shift; "$@"; local rc=$?; echo "$name exit $rc $(date +%T)" >> $R/results/t1054/exits.txt; return $rc; }
score() { bash $S/t1054_run_score.sh "$@" > $O/logs/score_$(echo "$*" | tr ' ' _).log 2>&1; }
step gen bash $S/t1054_run_gen.sh || exit 1
step voy score voy || exit 1
step "rows p000" score rows p000 & a=$!; step "rows p025" score rows p025 & b=$!
wait $a || exit 1; wait $b || exit 1
step "rows p050" score rows p050 & a=$!; step "rows p100" score rows p100 & b=$!
wait $a || exit 1; wait $b || exit 1
step L score L || exit 1
step report score report
