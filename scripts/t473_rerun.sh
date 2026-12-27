#!/bin/bash
# Rerun check: t473_rerun.sh WORKERS SCRATCH. K=0 on the full subset, K=1..4 on the small one.
W=$(git rev-parse --show-toplevel)
export VOYNICH_ANNEAL=$W/solver/target/release/anneal VOYNICH_ANNEAL_T473=$W/solver_t473/target/release/anneal VOYNICH_ORDER=5 VOYNICH_INIT_NOISE=0.001
cd ~/Source/voynich-research || exit 1
run() { PYTHONHASHSEED=$1 python3.14 -B -s "$W/scripts/t473_rerun.py" . ~/Source/voynich-log/dl/bible "$W/scripts" ~/Source/voynich-log/dl "$W/results/t473" "$2" "$3/k$1-$4" "$4" "PYTHONHASHSEED=$1"; echo "hashseed $1 $4 exit $?"; }
run 0 "$1" "$2" full
for k in 1 2 3 4; do run $k "$1" "$2" small; done
