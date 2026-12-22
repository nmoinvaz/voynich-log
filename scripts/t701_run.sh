#!/bin/sh
# t701_run.sh R D OUT PHASE...: gate, score and report phases. R is voynich-research, D is dl/. Two processes at nice 10.
R=$1; D=$2; OUT=$3; shift 3
S=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT"
run() {
  (cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$S/t701_sections.py" . "$D/bible" "$S" "$D" "$OUT" "$@")
}
for ph in "$@"; do
  if [ "$ph" = report ] || [ "$ph" = fixture ]; then
    run "$ph" > "$OUT/$ph.log" 2>&1; e=$?
  else
    run "$ph" ZL3b > "$OUT/$ph-a.log" 2>&1 &
    p1=$!
    run "$ph" IT2a > "$OUT/$ph-b.log" 2>&1 &
    p2=$!
    wait $p1; e=$?; wait $p2; e2=$?; [ $e -eq 0 ] && e=$e2
  fi
  echo "$ph exit $e $(date +%T)" >> "$OUT/done.txt"; [ $e -eq 0 ] || exit $e
done
