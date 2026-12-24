#!/bin/bash
# The two cells under hash seeds 0 to 59, one process at a time.
cd "$(dirname "$0")/.." || exit 1
for k in $(seq 0 59); do
  env PYTHONHASHSEED="$k" nice -n 10 python3.14 -P -s -B scripts/t1598_cells.py || exit 1
done >results/t1598/cells.tsv
