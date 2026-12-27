#!/bin/bash
# Runs the named phases in order: t473_phases.sh WORKERS PHASE...
W=$(git rev-parse --show-toplevel)
export VOYNICH_ANNEAL=$W/solver/target/release/anneal VOYNICH_ANNEAL_T473=$W/solver_t473/target/release/anneal VOYNICH_ORDER=5 VOYNICH_INIT_NOISE=0.001
workers=$1; shift
cd ~/Source/voynich-research || exit 1
for phase in "$@"; do
  python3.14 -B "$W/scripts/t473_run.py" . ~/Source/voynich-log/dl/bible "$W/scripts" ~/Source/voynich-log/dl "$W/results/t473" "$workers" "$phase" 1000000 128
  echo "phase $phase exit $?"
done
