#!/bin/sh
# t469_inputs.sh OUTDIR: hashes everything handed to the solver under PYTHONHASHSEED 0-4, two runs at a time. No solving.
D=$(dirname "$0"); OUT=$1
mkdir -p "$OUT"
one() { PYTHONHASHSEED=$1 sh "$D/t469_run.sh" "$OUT" inputs > "$OUT/inputs$1.txt" 2> "$OUT/inputs$1.err"; echo "inputs seed $1 exit $?"; }
for pair in "0 1" "2 3" 4; do
  for k in $pair; do one $k & done
  wait
done
for k in 0 1 2 3 4; do echo "seed $k: $(wc -l < "$OUT/inputs$k.txt" | tr -d ' ') jobs, sha256 $(shasum -a 256 < "$OUT/inputs$k.txt" | cut -c1-16)"; done
