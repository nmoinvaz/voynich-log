#!/bin/bash
# Usage: t1575_all.sh OUTDIR [JOB ...]   (map check, T630 repro, served jobs, scores)
set -eu
cd "$(dirname "$0")/.."
out=$(mkdir -p "$1" && cd "$1" && pwd)
shift
repo="$HOME/Source/voynich-research"
dl="$HOME/Source/voynich-log/dl"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
py=(nice -n 10 uv run --no-project --offline --with numpy==2.5.5 --python python3.14 python -I -B)
args=("$repo" "$dl/bible" "$PWD/scripts" "$dl")

jobs=(t219 t225 t395 t412b t412c t412d t419b t419d t327 t327c t384b t380 t332 t330 t404 t407 t358
  t386 t367 t369 t391 t375 t377 t383a t402 t403 t409 t434a t434b t434g t434i t434k t434l
  item3 t326 t194 t611 t630)
if [ "$#" -gt 0 ]; then jobs=("$@"); fi

"${py[@]}" scripts/t1575_map.py "$dl" "$out" "$out/served"
"${py[@]}" scripts/t1575_run.py repro "${args[@]}" "$out/zl"
"${py[@]}" scripts/t1575_run.py FG "${args[@]}" "$out/fg" "${jobs[@]}"
if [ "${#jobs[@]}" -eq 38 ]; then
  mkdir -p "$out/score_fg" "$out/score_gc"
  "${py[@]}" scripts/t646_score.py results/t646/zl "$out/fg" "$out/score_fg/scores.md" "$out/score_fg/scores.json" >/dev/null
  "${py[@]}" scripts/t646_score.py results/t646/zl results/t646/gc "$out/score_gc/scores.md" "$out/score_gc/scores.json" >/dev/null
fi
