#!/bin/bash
# Replay T756's gate, score, six planted faults and graph. Run from the worktree root.
. scripts/t1223_env.sh
OUT=results/t1223/replay
mkdir -p "$OUT"
: > "$OUT/exits.txt"
for mode in gate score; do
    name=gate.md; [ $mode = score ] && name=tables.md
    "${PY[@]}" scripts/t756_section.py "${ARGV[@]}" $mode > "$OUT/$name"
    echo "$mode $?" >> "$OUT/exits.txt"
done
for fault in section page plant unit local gate; do
    "${PY[@]}" scripts/t756_section.py "${ARGV[@]}" score --mutate=$fault > /dev/null 2> "$OUT/mutate_$fault.err"
    code=$?
    echo "score --mutate=$fault $code $(tail -1 "$OUT/mutate_$fault.err")" >> "$OUT/exits.txt"
    mv "$OUT/mutate_$fault.err" ~/.Trash/t1223_mutate_$fault.$$.err
done
nice -n 10 python3.14 -I -B scripts/t1223_graph.py
echo "graph $?" >> "$OUT/exits.txt"
cat "$OUT/exits.txt"
