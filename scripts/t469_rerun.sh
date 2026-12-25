#!/bin/sh
# t469_rerun.sh OUTDIR SCRATCH: every solve phase again under PYTHONHASHSEED=1, compared with OUTDIR,
# then everything handed to the solver hashed under seeds 0-4.
D=$(dirname "$0"); OUT=$1; T=$2
mkdir -p "$T"
export PYTHONHASHSEED=1
for set in "naibbe rev mirror" "naibbe kt" "naibbe mr" "control rev mirror" "voynich rev mirror" "timm rev mirror" report; do
  sh "$D/t469_run.sh" "$T" $set > /dev/null 2>> "$T/rerun.err"; e=$?
  echo "$set exit $e"; [ $e -eq 0 ] || exit $e
done
for f in naibbe.jsonl control.jsonl voynich.jsonl timm.jsonl tables.md; do cmp "$OUT/$f" "$T/$f"; echo "cmp $f exit $?"; done
for k in 0 1 2 3 4; do
  PYTHONHASHSEED=$k sh "$D/t469_run.sh" "$T" inputs > "$T/inputs$k.txt" 2>> "$T/rerun.err"; e=$?
  echo "inputs seed $k exit $e sha256 $(shasum -a 256 < "$T/inputs$k.txt" | cut -c1-16)"
done
cp "$T/inputs0.txt" "$OUT/inputs.txt"
