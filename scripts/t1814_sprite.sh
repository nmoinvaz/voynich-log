#!/bin/sh
# Runs on a sprite from its own folder: t1814_sprite.sh JOBS LOG OUT. 7 solves at a time; a job with a report in OUT is skipped.
# A job line is "id mode problem seed". A log line is "id exit user system wall".
cd "$(dirname "$0")" || exit 1
if [ "$1" = one ]; then
  log=$2 out=$3 id=$4 mode=$5 prob=$6 seed=$7
  [ -s "$out/$id.gz" ] && exit 0
  { cat "p/$prob.head" p/train.txt; sed "s/@SEED@/$seed/" "p/$prob.tail"; } |
    bash -c 'TIMEFORMAT="%3U %3S %3R"; { time ./gibbs_t1801 "$1" > "$2" 2> "$2.err"; } 2> "$2.time"' _ "$mode" "tmp/$out.$id"
  code=$?
  echo "$id $code $(cat "tmp/$out.$id.time")" >> "$log"
  [ $code = 0 ] && gzip -n -c "tmp/$out.$id" > "$out/$id.gz"
  exit $code
fi
mkdir -p tmp "$3" log
xargs -n 4 -P 7 sh "$(basename "$0")" one "$2" "$3" < "$1"
