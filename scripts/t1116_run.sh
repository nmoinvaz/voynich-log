#!/bin/sh
# Usage: t1116_run.sh DL OUT SCRATCH   (from anywhere; one process at a time)
set -e
here=$(dirname "$0")
dl=$1
out=$2
tmp=$3
mkdir -p "$out" "$tmp"
python -I -B "$here/t1116_recount.py" "$dl" "$out/run" --set preset=t834
python -I -B "$here/t1116_compare.py" "$dl" "$out/run" "$out/checks.csv"
python -I -B "$here/t1116_unstated.py" "$dl" "$out" "$tmp"
# not -I: the hash seed must be read from the environment
python -B "$here/t1116_hashseed.py" "$dl" "$out"
