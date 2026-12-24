#!/bin/sh
# Usage: t1721_all.sh REPO DL SCRATCH OUTDIR HASHSEED
set -e
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$3" "$4"
for p in 0 0.5 1; do
  for seed in 980 981 982 983 984; do
    case $p in 0) n=p0 ;; 0.5) n=p50 ;; 1) n=p100 ;; esac
    PYTHONHASHSEED=$5 nice -n 10 python3.14 -B -s "$here/t1721_run.py" "$1" "$2" "$3" "$p" "$seed" "$4/${n}_seed$seed.json"
  done
done
