#!/bin/sh
# Run one step.
# Usage: t1760_run.sh counts|size|forecast|control|score|sides DL OUT
set -eu
phase=$1 dl=$2 out=$3
script=$(dirname "$0")/t1760.py
mkdir -p "$out"
case $phase in
counts | control | score | sides) nice -n 10 python3.14 -B -s "$script" "$phase" "$dl" "$out" ;;
size | forecast) nice -n 10 python3.14 -B -s "$script" "$phase" "$out" ;;
*)
    echo "unknown step: $phase" >&2
    exit 2
    ;;
esac
