#!/bin/sh
# t753_graph.py writes beside its inputs, so run an unchanged copy in a temporary tree
cd "$(dirname "$0")/.." || exit 1
tree=$(mktemp -d) || exit 1
mkdir -p "$tree/scripts" "$tree/results/t753" "$tree/results/t749"
cp scripts/t753_graph.py scripts/data_graphs.py "$tree/scripts/"
cp results/t1219/replay/gate.md results/t1219/replay/tables.md "$tree/results/t753/"
cp results/t749/tables.md "$tree/results/t749/"
nice -n 10 python3.14 -I -B "$tree/scripts/t753_graph.py" &&
    cp "$tree/results/t753/t753.svg" results/t1219/replay/t753.svg
