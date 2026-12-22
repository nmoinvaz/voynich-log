#!/bin/sh
cd "$(dirname "$0")/.." || exit 1
D="${1:-C:/Users/nathan/Source/voynich-research/voynich_20261028/data}"
O="${2:-results/t964}"
nice -n 10 python3 -I -B scripts/t964_recount.py "$D" "$O" --unstated=jsel=nearest --unstated=qwords=keep --unstated=edge=char --sweep --name=unstated.csv
nice -n 10 python3 -I -B scripts/t964_recount.py "$D" "$O" --sweep --name=unstated_final.csv
