#!/bin/sh
# Usage: t1564_run.sh DL OUT
set -e
here=$(dirname "$0")
for seed in replay 0 1 2 3 4; do
  nice -n 10 python3.14 -I -B "$here/t1564_code.py" "$1" "$2" "$seed"
done
