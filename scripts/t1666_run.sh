#!/bin/bash
# usage: t1666_run.sh <dl> <outdir> [hash seed]
cd "$(dirname "$0")/.." || exit 1
mkdir -p "$2"
env PYTHONHASHSEED="${3:-0}" nice -n 10 python3.14 -B -s scripts/t1666_recount.py \
    "$1" results/t442/t442b_tables.json "$2"
