#!/bin/bash
# Run every recount twice and compare the outputs.
set -eu
cd "$(dirname "$0")/.."
out=results/t1561
again="${1:?scratch directory for the second run}"
run() { # script argument name
  nice -n 10 python3.14 -I -B "$1" "$2" "$out" > "$out/counts_$3.log"
  echo "$3 run 1 exit $?"
  nice -n 10 python3.14 -I -B "$1" "$2" "$again" > "$again/counts_$3.log"
  echo "$3 run 2 exit $?"
  cmp "$out/counts_$3.json" "$again/counts_$3.json"
  cmp "$out/counts_$3.log" "$again/counts_$3.log"
  echo "$3 cmp exit $?"
}
for name in plan oldbrace; do
  run scripts/t1561_recount.py "$name" "$name"
done
for seeds in own same; do
  run scripts/t1561_code.py "$seeds" "code_$seeds"
done
for dir in "$out" "$again"; do
  nice -n 10 python3.14 -I -B scripts/t1561_toggles.py "$dir" > "$dir/toggles.log"
  echo "toggles exit $?"
done
cmp "$out/toggles.json" "$again/toggles.json"
cmp "$out/toggles.log" "$again/toggles.log"
echo "toggles cmp exit $?"
nice -n 10 python3.14 -I -B scripts/t1561_checks.py "$out" > "$out/checks.log"
nice -n 10 python3.14 -I -B scripts/t1561_checks.py "$again" > "$again/checks.log"
cmp "$out/checks.csv" "$again/checks.csv"
cmp "$out/checks.log" "$again/checks.log"
echo "checks exit $?"
