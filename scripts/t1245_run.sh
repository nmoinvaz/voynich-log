#!/bin/sh
# usage: t1245_run.sh TREE [extra gate argument]
# Runs the unchanged T846 gate in a copy of scripts/, so its outputs land in TREE/results/t846.
set -eu
W=$(cd "$(dirname "$0")/.." && pwd)
T=$1
shift
mkdir -p "$T/results/t846"
cp -R "$W/scripts/." "$T/scripts"
for f in "$W"/results/*; do
    b=${f##*/}
    [ "$b" = t846 ] || [ -e "$T/results/$b" ] || ln -s "$f" "$T/results/$b"
done
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
cd "$T"
exec nice -n 10 uv run -q --no-project --with numpy==2.5.5 python -I -B scripts/t846_gate.py \
    "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" scripts "$HOME/Source/voynich-log/dl" "$@"
