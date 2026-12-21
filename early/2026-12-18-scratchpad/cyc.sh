#!/bin/bash
# cyc.sh TAG MOVES RESTARTS NOISE BIN...: best-of-2 cycles per binary on bench/TAG.body, and whether outputs match
SP=$(dirname "$0"); t=$1; m=$2; r=$3; z=$4; shift 4
body=$(awk -v m=$m -v r=$r '{ $4 = m; $5 = r; print }' $SP/bench/$t.body)
line="$t $z"; ref=""
for bin in "$@"; do
  best=""; for rep in 1 2; do
    o=$( { VOYNICH_INIT_NOISE=$z nice -n 10 /usr/bin/time -l $bin <<< "$body" > $SP/cyc.out; } 2>&1 | awk '/cycles elapsed/ {print $1}')
    [ -z "$best" ] || [ "$o" -lt "$best" ] && best=$o
  done
  h=$(md5 -q $SP/cyc.out); [ -z "$ref" ] && ref=$h
  line="$line $(echo "scale=2; $best / 1000000000" | bc)G$([ "$h" = "$ref" ] && echo "" || echo "!DIFF")"
done
echo "$line"
