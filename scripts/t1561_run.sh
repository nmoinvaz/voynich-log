#!/bin/bash
# Run the recount twice and compare the outputs.
set -eu
cd "$(dirname "$0")/.."
out=results/t1561
again="${1:?scratch directory for the second run}"
for name in plan oldbrace; do
  nice -n 10 python3.14 -I -B scripts/t1561_recount.py "$name" "$out" > "$out/counts_$name.log"
  echo "$name run 1 exit $?"
  nice -n 10 python3.14 -I -B scripts/t1561_recount.py "$name" "$again" > "$again/counts_$name.log"
  echo "$name run 2 exit $?"
  cmp "$out/counts_$name.json" "$again/counts_$name.json"
  cmp "$out/counts_$name.log" "$again/counts_$name.log"
  echo "$name cmp exit $?"
done
