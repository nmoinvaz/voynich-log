#!/bin/sh
# Usage, from the repo root: t967_run.sh DL OUTDIR
set -e
mkdir -p "$2"
for step in recount reference unstated checks; do
    python -I -B "scripts/t967_$step.py" "$1" "$2"
done
