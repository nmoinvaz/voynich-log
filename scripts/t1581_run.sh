#!/bin/sh
# Run the recount twice from the worktree root and compare the outputs.
set -eu
data=$1
scratch=$2
mkdir -p "$scratch/a" "$scratch/b"
nice -n 10 python3.14 -I -B scripts/t1581_count.py . "$data" "$scratch/a" > "$scratch/a/count.log"
nice -n 10 python3.14 -I -B scripts/t1581_count.py . "$data" "$scratch/b" > "$scratch/b/count.log"
for f in gate.csv witnesses.csv totals.csv changes.csv count.log; do
    cmp "$scratch/a/$f" "$scratch/b/$f"
    cp "$scratch/a/$f" "results/t1581/$f"
    echo "identical $f"
done
