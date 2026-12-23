#!/bin/sh
# t1094_run.sh OUT: T660's repro, gc, report and graph, one process at a time, at nice 10
W=$(cd "$(dirname "$0")/.." && pwd)
R=$HOME/Source/voynich-research
D=$HOME/Source/voynich-log/dl
OUT=$1
mkdir -p "$OUT"
py() { nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -I -B "$@"; }
run() { (cd "$R" && py "$W/scripts/t660_gallows.py" . "$D/bible" "$W/scripts" "$D" "$OUT" "$@"); }
for phase in repro gc report; do
  run $phase > "$OUT/$phase.log" 2>&1; e=$?
  echo "$phase exit $e"
  [ $e -eq 0 ] || exit 1
done
py "$W/scripts/t660_graph.py" "$OUT" > "$OUT/graph.log" 2>&1; echo "graph exit $?"
for m in flag fixture; do
  t=$(mktemp -d /private/tmp/claude-501/t1094_mutate.XXXXXX)
  (cd "$R" && py "$W/scripts/t660_gallows.py" . "$D/bible" "$W/scripts" "$D" "$t" repro "--mutate=$m") > "$OUT/mutate_$m.log" 2>&1
  echo "mutate $m exit $? (nonzero expected)"
done
