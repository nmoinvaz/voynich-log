#!/bin/bash
# Usage: t1176_run.sh TREE (an empty folder outside the repo). Runs T741's unchanged scripts there.
set -u
W=$(cd "$(dirname "$0")/.." && pwd)
T=$1
OUT=$W/results/t1176/replay
mkdir -p "$T/scripts" "$T/results/t741" "$OUT"
cp "$W"/scripts/*.py "$T/scripts/"
for e in "$W"/results/*; do
  n=$(basename "$e")
  [[ $n == t741 || $n == t1176 || -e $T/results/$n ]] || ln -s "$e" "$T/results/$n"
done
for e in "$W"/*; do n=$(basename "$e"); [[ -e $T/$n ]] || ln -s "$e" "$T/$n"; done
cp "$W/results/t741/gate.md" "$T/results/t741/"
export OMP_NUM_THREADS=1
A=("$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" "$T/scripts" "$HOME/Source/voynich-log/dl")
py() { nice -n 10 uv run -q --no-project --with numpy python -I -B "$@"; }
step() { local name=$1 out=$2; shift 2; SECONDS=0; py "$@" > "$out"; echo "$name exit $? ${SECONDS}s" >> "$OUT/run.log"; }
: > "$OUT/run.log"
cd "$T" || exit 1
step fixture "$OUT/fixture.txt" scripts/t741_edges.py "${A[@]}" fixture
for m in exclude drop position sign exchange page move verdict; do
  step "mutate=$m" /dev/null scripts/t741_edges.py "${A[@]}" fixture --mutate=$m 2>/dev/null
done
step gate "$OUT/gate.md" scripts/t741_edges.py "${A[@]}" gate
step score "$OUT/tables.md" scripts/t741_edges.py "${A[@]}" score
cp results/t741/observed.json "$OUT/observed.json"
step score2 "$OUT/tables2.md" scripts/t741_edges.py "${A[@]}" score
cmp "$OUT/tables.md" "$OUT/tables2.md" && cmp "$OUT/observed.json" results/t741/observed.json
echo "two score runs identical exit $?" >> "$OUT/run.log"
mv "$OUT/tables2.md" "$T/"
step after "$OUT/after.md" scripts/t741_after.py "${A[@]}"
cp "$OUT/after.md" results/t741/after.md
# -I would hide data_graphs.py, which the graph script imports from its own folder
SECONDS=0; nice -n 10 uv run -q --no-project --with numpy python -B scripts/t741_graph.py > "$OUT/graph.txt"; echo "graph exit $? ${SECONDS}s" >> "$OUT/run.log"
cp results/t741/t741.svg "$OUT/t741.svg"
