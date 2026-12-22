#!/bin/sh
# t660_run.sh R D OUT: T660's repro and gc phases as two parallel processes at nice 10, then the report. R is voynich-research, D is dl/
R=$1; D=$2; OUT=$3
S=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT"
run() {
  (cd "$R" && nice -n 10 uv run --no-project --python ~/.local/bin/python3.14 --with numpy python -P -B "$S/t660_gallows.py" . "$D/bible" "$S" "$D" "$OUT" "$1")
}
run repro > "$OUT/repro.log" 2>&1 &
p1=$!
run gc > "$OUT/gc.log" 2>&1 &
p2=$!
wait $p1; e1=$?
echo "repro exit $e1 $(date +%T)" >> "$OUT/done.txt"
wait $p2; e2=$?
echo "gc exit $e2 $(date +%T)" >> "$OUT/done.txt"
[ $e1 -eq 0 ] && [ $e2 -eq 0 ] || exit 1
run report > "$OUT/report.log" 2>&1
echo "report exit $? $(date +%T)" >> "$OUT/done.txt"
echo "all done" >> "$OUT/done.txt"
