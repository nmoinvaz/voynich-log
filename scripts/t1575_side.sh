#!/bin/bash
# Usage: t1575_side.sh OUTDIR   (T419b over hash seeds 0-4; CD2a's three unrun jobs; needs t1575_all.sh OUTDIR first)
set -eu
cd "$(dirname "$0")/.."
out=$(cd "$1" && pwd)
repo="$HOME/Source/voynich-research"
dl="$HOME/Source/voynich-log/dl"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
py=(nice -n 10 uv run --no-project --offline --with numpy==2.5.5 --python python3.14 python)
args=("$repo" "$dl/bible" "$PWD/scripts" "$dl")

# T646's child, without -I so that PYTHONHASHSEED takes effect
for seed in 0 1 2 3 4; do
  mkdir -p "$out/seeds/$seed"
  PYTHONHASHSEED=$seed "${py[@]}" -B -s -P scripts/t646_run.py "${args[@]}" "$out/seeds/$seed" GC \
    --child t419b "$out/served/FG-eva.txt" >"$out/seeds/$seed/t419b.out" 2>"$out/seeds/$seed/t419b.log"
  echo "seed $seed done"
done

"${py[@]}" -I -B scripts/t1575_run.py CD "${args[@]}" "$out/cd" t434b t611 t630
