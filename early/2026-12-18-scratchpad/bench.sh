#!/bin/bash
# bench.sh BIN TAG MOVES RESTARTS [NOISE]: runs BIN on bench/TAG.body with moves and restarts replaced; prints seconds, then output
SP=$(dirname "$0"); b=$SP/bench/$2.body
body=$(awk -v m="$3" -v r="$4" '{ $4 = m; $5 = r; print }' "$b")
s=$(perl -MTime::HiRes=time -e 'print time')
out=$(VOYNICH_INIT_NOISE=${5:-0.001} nice -n 10 "$1" <<< "$body")
e=$(perl -MTime::HiRes=time -e 'print time')
echo "$(echo "$e - $s" | bc) $(echo "$out" | head -1) $(echo "$out" | md5 -q)"
