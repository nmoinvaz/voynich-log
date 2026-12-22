#!/bin/sh
cd "$(dirname "$0")/.." || exit 1
nice -n 10 python3 -I -B scripts/t961_recount.py "${1:-C:/Users/nathan/Source/voynich-log/dl}" "${2:-results/t961}" --sweep
