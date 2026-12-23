#!/bin/sh
# Replay of T646, one process at a time. Run from anywhere.
set -u
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root" || exit 1
archive=${ARCHIVE:-$HOME/Source/voynich-research}
dl=${DATA:-$HOME/Source/voynich-log/dl}
out=results/t1093/replay
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p "$out"
py() { nice -n 10 uv run -q --no-project --with numpy python -I -B "$@"; }
step() { name=$1; shift; "$@"; rc=$?; echo "$name exit $rc" >> "$out/steps.log"; }
args="$archive $dl/bible scripts $dl"

step zl py scripts/t646_run.py $args "$out/zl" ZL t219 t225 t327 t358 t369 t375 t383a t434b t630
step gc py scripts/t646_run.py $args "$out/gc" GC t219 t225 t395 t412b t412c t412d t419b t419d t327 t327c \
  t384b t380 t332 t330 t404 t407 t358 t386 t367 t369 t391 t375 t377 t383a t402 t403 t409 \
  t434a t434b t434g t434i t434k t434l item3 t326 t194 t611 t630
step check py scripts/t646_check.py "$out/zl" "$out/controls.md" > "$out/check.out"
step score_stored py scripts/t646_score.py results/t646/zl results/t646/gc "$out/stored_scores.md" "$out/stored_scores.json" > "$out/score_stored.out"
step score_replay py scripts/t646_score.py results/t646/zl "$out/gc" "$out/scores.md" "$out/scores.json" > "$out/score_replay.out"
step explore py scripts/t646_explore.py $args > "$out/exploratory.md"
