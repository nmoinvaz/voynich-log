#!/bin/bash
# t1592_run.sh: run both counts twice and compare. Run from the worktree root.
out=results/t1592
again=$(mktemp -d)
log=$out/run.log
: > "$log"

run() {
    nice -n 10 python3.14 -I -B "$@" >> "$log" 2>&1
    echo "exit $? : python3.14 -I -B ${1} -> ${!#}" | sed "s|$again|<scratch>|g; s|$HOME|~|g" >> "$log"
}

run scripts/t1592_count.py "$HOME/Source/voynich-log/dl" "$out"
run scripts/t1592_recount.py . "$HOME/Source/voynich-log/dl" "$out"
run scripts/t1592_count.py "$HOME/Source/voynich-log/dl" "$again"
run scripts/t1592_recount.py . "$HOME/Source/voynich-log/dl" "$again"

for f in "$again"/*.csv; do
    cmp "$f" "$out/$(basename "$f")"
    echo "cmp exit $? : $(basename "$f")" >> "$log"
done

for f in "$out"/counts_*.csv; do
    awk -f scripts/t1592_planrule.awk "$f" >> "$log"
done
