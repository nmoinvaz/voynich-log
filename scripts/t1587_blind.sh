#!/bin/sh
# run the recount twice and compare; arguments: data folder, output folder, scratch folder
set -e
nice -n 10 python3 -I -B scripts/t1587_count.py "$1" "$2"
nice -n 10 python3 -I -B scripts/t1587_count.py "$1" "$3"
cmp "$2/counts.json" "$3/counts.json"
echo identical
