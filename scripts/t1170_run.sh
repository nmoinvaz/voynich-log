#!/bin/bash
# Run from anywhere: scripts/t1170_run.sh DL
set -u
cd "$(dirname "$0")/.." || exit 1
DL=$1
out=results/t1170/replay
mkdir -p "$out"
log=results/t1170/run.log
: > "$log"
py=(nice -n 10 uv run -q --no-project --with numpy python -I -B)
args=("$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" scripts "$DL")

step() {
    local name=$1 dest=$2 start=$SECONDS code
    shift 2
    "$@" > "$dest" 2> "$out/$name.err"
    code=$?
    echo "$name exit=$code seconds=$((SECONDS - start)) $(tail -n 1 "$out/$name.err")" >> "$log"
    [ -s "$out/$name.err" ] || mv "$out/$name.err" "$HOME/.Trash/t1170-$name-$$.err"
}

step report "$out/tables.md" "${py[@]}" scripts/t697_second.py "${args[@]}"
step second "$out/tables2.md" "${py[@]}" scripts/t697_second.py "${args[@]}"
for m in minimum retain mean touch tables baseline; do
    step "mutate-$m" "$out/mutate-$m.out" "${py[@]}" scripts/t697_second.py "${args[@]}" "--mutate=$m"
    [ -s "$out/mutate-$m.out" ] || mv "$out/mutate-$m.out" "$HOME/.Trash/t1170-mutate-$m-$$.out"
done
sed 's#"results/t697"#"results/t1170/replay"#' scripts/t697_graph.py > scripts/t1170_graph_patched.py
step graph "$out/graph.out" "${py[@]}" scripts/t1170_graph_patched.py
[ -s "$out/graph.out" ] || mv "$out/graph.out" "$HOME/.Trash/t1170-graph-$$.out"
cat "$log"
