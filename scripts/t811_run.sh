#!/bin/sh
# Usage: t811_run.sh FG|CD OUTDIR
# OUTDIR's sibling zl/ must hold T630's ZL counts (repro.json), made by:
#   t630_alternation.py REPO BIBLES SCRIPTS DL results/t811/zl repro
set -eu
key=$1
mkdir -p "$2"
out=$(cd "$2" && pwd)
scripts=$(cd "$(dirname "$0")" && pwd)
data=${DATA:-$HOME/Source/voynich-log/dl}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd "${ARCHIVE:-$HOME/Source/voynich-research}"
exec nice -n 10 uv run -q --no-project --with numpy python -I -B -u "$scripts/t811_run.py" . "$data/bible" "$scripts" "$data" "$out" "$key" \
  t219 t225 t395 t412b t412c t412d t419b t419d t327 t327c t384b t380 t332 t330 t404 t407 t358 t386 t367 t369 t391 t375 t377 t383a \
  t402 t403 t409 t434a t434b t434g t434i t434k t434l item3 t326 t194 t611 t630
