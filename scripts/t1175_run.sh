#!/bin/bash
# usage: scripts/t1175_run.sh, from anywhere
cd "$(dirname "$0")/.." || exit 1
repo=$HOME/Source/voynich-research
dl=$HOME/Source/voynich-log/dl
out=results/t1175/replay
log=results/t1175/run.log
py() { PYTHONDONTWRITEBYTECODE=1 nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B "$@"; }
lines() { py scripts/t735_lines.py "$repo" "$dl/bible" scripts "$dl" "$@"; }
step() {
    local name=$1 start=$SECONDS
    shift
    "$@"
    echo "$name exit=$? seconds=$((SECONDS - start))" >> "$log"
}
: > "$log"
step control lines control > "$out/control.txt"
step score lines score > "$out/tables.md"
for m in exchange page odds edge; do
    step "mutate-$m" lines control --mutate=$m > "$out/mutate-$m.txt" 2>&1
done
sed 's|/ "results/t735"|/ "results/t1175/replay"|' scripts/t735_graph.py > scripts/t1175_graph.py
step graph py scripts/t1175_graph.py > "$out/graph.txt"
cat "$log"
