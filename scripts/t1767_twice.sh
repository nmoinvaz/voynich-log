#!/bin/sh
# t1767_twice.sh OUTDIR AGAINDIR: score into OUTDIR beside a full second run into AGAINDIR (2 processes), then compare
dir="$(dirname "$0")"
sh "$dir/t1767_run.sh" score "$1" 0 &
first=$!
for mode in gate control score; do sh "$dir/t1767_run.sh" "$mode" "$2" 1 || exit 1; done
wait "$first" || exit 1
cd "$dir/.." || exit 1
status=0
for f in gate.md control.md score.md score.json; do
  cmp "$1/$f" "$2/$f"
  code=$?
  echo "cmp $f exit $code"
  [ "$code" = 0 ] || status=1
done > "$1/cmp.txt"
exit $status
