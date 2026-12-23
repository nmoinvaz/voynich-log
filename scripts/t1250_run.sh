#!/bin/bash
# T1250 replay of T916. Run from the worktree root: scripts/t1250_run.sh
# DL (default ~/Source/voynich-log/dl) holds bible/ and verse/.
set -u
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
REPO=${REPO:-$HOME/Source/voynich-research}
SRC=${DL:-$HOME/Source/voynich-log/dl}
DLL=/private/tmp/claude-501/t1250_dl
mkdir -p "$DLL/bible-corpus"
ln -sfn "$SRC/bible" "$DLL/bible-corpus/bibles"
ln -sfn "$SRC/verse" "$DLL/verse"
OUT=results/t1250/replay
mkdir -p $OUT/logs
cp results/t916/plan.md results/t916/plan.sha256 $OUT/
EXITS=$OUT/logs/exits.txt
: > $EXITS
run() { # name, script, args...
  local name=$1; shift
  local t0=$SECONDS
  nice -n 10 uv run -q --no-project --with numpy python -I -B "$@" > $OUT/logs/$name.txt 2>&1
  local rc=$?
  echo "$name exit $rc seconds $((SECONDS - t0))" >> $EXITS
}
q() { local name=$1; shift; run "$name" scripts/t916_quota.py "$REPO" "$DLL" $OUT "$@"; }
q reader reader
for i in 0 1 2 3; do q gates$i gates $i; done
for k in 0 1 2 3; do q controls$k controls $k/4; done
q merge merge
q det det results/t916 gates_IT2a-A.csv gates_IT2a-B.csv gates_ZL3b-A.csv gates_ZL3b-B.csv \
  controls_part0of4.csv controls_part1of4.csv controls_part2of4.csv controls_part3of4.csv
q score score
q beside beside
run graph scripts/t916_graph.py $OUT
q dry1 dry 1
q dry3 dry 3
echo done >> $EXITS
