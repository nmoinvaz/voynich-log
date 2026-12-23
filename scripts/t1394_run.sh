#!/bin/bash
# usage: t1394_run.sh DL OUT RESEARCH   (DL = ivtff folder; OUT = results folder with first/ already in it;
# RESEARCH = research checkout, for the reviewed-code run made after the counts are committed)
set -e
DL=$1
OUT=$2
RESEARCH=$3
cd "$(dirname "$0")/.."
PY="py -3.10 -I -B"
run() { d=$1; shift; $PY scripts/t1394_recount.py "$DL" "$OUT/$d" "$@" > /dev/null; }
run judged --preset reviewed
for f in words=free apos=drop dash=break marker=any shuf=1 brace=delete glyph=char alt=second tilde=space comma165=nospace pages=all loci=all; do
  run "flip_${f/=/_}" --preset reviewed --set "$f"
done
run draws500 --preset reviewed --draws 500
py -3.10 -B scripts/t1394_reviewed.py "$RESEARCH" "$DL/.." "$OUT/reviewed" > /dev/null
$PY scripts/t1394_compare.py "$DL" "$OUT" "$OUT" > "$OUT/compare.log"
echo done
