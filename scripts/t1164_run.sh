#!/bin/sh
# Replay T638 in a scratch copy of the tree, so the unchanged scripts write there.
set -eu
wt=$(cd "$(dirname "$0")/.." && pwd)
tree=${1:?scratch dir}
out=$wt/results/t1164/replay
mkdir -p "$tree/results/t638" "$out"
cp -R "$wt/scripts" "$tree/"
for t in t583 t586 t611 t635; do cp -R "$wt/results/$t" "$tree/results/"; done
cd "$tree"
run() {
    s=$1; shift
    nice -n 10 uv run -q --no-project --with numpy python -I -B "$tree/scripts/t1164_serial.py" "$tree/scripts/$s" \
        "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" scripts "$HOME/Source/voynich-log/dl" "$@"
}
step() {
    name=$1; shift
    rc=0; start=$(date +%s)
    run "$@" > "$out/$name.md" || rc=$?
    echo "$name exit $rc seconds $(($(date +%s) - start))" | tee -a "$out/run.log"
}
: > "$out/run.log"
step facts t638_marks.py facts
step controls t638_marks.py controls
cp results/t638/controls.json "$out/"
step marks t638_marks.py score
step posthoc t638_marks.py posthoc
step recompute t638_recompute.py
