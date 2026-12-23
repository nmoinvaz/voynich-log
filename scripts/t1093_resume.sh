#!/bin/sh
# The part of t1093_run.sh left after the first run was killed as GC item3 started.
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

step gc_rest py scripts/t646_run.py $args "$out/gc" GC item3 t326 t194 t611 t630
step check py scripts/t646_check.py "$out/zl" "$out/controls.md" > "$out/check.out"
step score_stored py scripts/t646_score.py results/t646/zl results/t646/gc "$out/stored_scores.md" "$out/stored_scores.json" > "$out/score_stored.out"
step score_replay py scripts/t646_score.py results/t646/zl "$out/gc" "$out/scores.md" "$out/scores.json" > "$out/score_replay.out"
step explore py scripts/t646_explore.py $args > "$out/exploratory.md"
