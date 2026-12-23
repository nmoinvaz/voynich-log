#!/usr/bin/env bash
# run from the worktree root
out=results/t1207/replay
py=(nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B)
args=("$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" scripts "$HOME/Source/voynich-log/dl")
log=$out/exit_codes.txt
: > "$log"
run() {
    local name=$1 dest=$2 script=$3
    shift 3
    local start=$SECONDS code=0
    "${py[@]}" "scripts/$script" "${args[@]}" "$@" > "$out/$dest" 2> "$out/$name.err" || code=$?
    [[ -s $out/$name.err ]] || mv "$out/$name.err" "$HOME/.Trash/t1207-$name-$$.err"
    printf '%s exit=%s seconds=%s %s %s\n' "$name" "$code" "$((SECONDS - start))" "$script" "$*" >> "$log"
}
run screen screen.md t658_screen.py
run original controls.md t658_pairs.py --original
run amended tables.md t658_pairs.py
run mutate-self mutate-self.log t658_screen.py --mutate=self
for m in bh reverse target cutoff tie; do
    run "mutate-$m" "mutate-$m.log" t658_pairs.py "--mutate=$m"
done
