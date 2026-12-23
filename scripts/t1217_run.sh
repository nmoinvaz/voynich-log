#!/bin/bash
# Run from the worktree root. Writes only under results/t1217/replay.
R="$HOME/Source/voynich-research" DL="$HOME/Source/voynich-log/dl"
OUT=results/t1217/replay
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p "$OUT"
printf 'step\texit\tseconds\n' > "$OUT/exit_codes.tsv"

py() { nice -n 10 uv run -q --no-project -p 3.14 --with numpy python -I -B "$@"; }
t744() { local s="$1"; shift; py "scripts/t744_$s.py" "$R" "$DL/bible" scripts "$DL" "$@"; }
step() {
    local name="$1" out="$2" start=$SECONDS
    shift 2
    "$@" > "$out" 2> "$OUT/$name.err"
    printf '%s\t%s\t%s\n' "$name" "$?" "$((SECONDS - start))" >> "$OUT/exit_codes.tsv"
    [ -s "$OUT/$name.err" ] || mv "$OUT/$name.err" "$HOME/.Trash/t1217_$name.$$.err"
}

step fixture "$OUT/fixture.log" t744 shared fixture
step gate    "$OUT/gate.md"     t744 shared gate
step score   "$OUT/tables.md"   t744 shared score
step source  "$OUT/audit.md"    t744 source
step graph   "$OUT/graph.md"    py scripts/t1217_graph.py
for m in mass page tie gate; do
    step "mutate_$m" "$OUT/mutate_$m.log" t744 shared score --mutate="$m"
done
step mutate_offset "$OUT/mutate_offset.log" t744 source --mutate=offset
