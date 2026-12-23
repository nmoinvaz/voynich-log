#!/bin/bash
# Replays T773 one process at a time; every output goes under results/t1228/replay.
W=$(cd "$(dirname "$0")/.." && pwd)
R=~/Source/voynich-research; D=~/Source/voynich-log/dl; S="$W/scripts"; OUT="$W/results/t1228/replay"
cd "$R" || exit 1
last=0
save() { # commit and push finished outputs at most every 8 minutes
  (( SECONDS - last < 480 )) && return
  last=$SECONDS
  git -C "$W" add results/t1228/replay && git -C "$W" commit -qm "Save T1228 replay progress" && git -C "$W" push -q origin runs/i831-t1228
}
run() { # script outdir tag phase args...
  local script=$1 out=$2 tag=$3; shift 3
  mkdir -p "$out"
  PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$S/$script" . "$D/bible" "$S" "$D" "$out" "$@" > "$out/$tag.log" 2>&1
  local rc=$?
  echo "$tag exit $rc $(date +%T)" >> "$OUT/done.txt"
  save
}
run t773_distance.py "$OUT" fixture fixture
for m in lowgate nodmatch linecls d1flip plantall gateb plantflat; do run t773_distance.py "$OUT" "fixture_--mutate=$m" fixture --mutate=$m; done
run t773_distance.py "$OUT" count count
run t773_distance.py "$OUT" count_--inner count --inner
for r in ZL3b IT2a; do run t773_distance.py "$OUT" gate_$r gate $r; run t773_distance.py "$OUT" gate_${r}_--inner gate $r --inner; done
for r in ZL3b IT2a; do run t773_distance.py "$OUT" score_$r score $r; run t773_distance.py "$OUT" score_${r}_--inner score $r --inner; done
run t773_distance.py "$OUT" report report
nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 python -P -s -B "$S/t1228_t773_graph.py" > "$OUT/graph.log" 2>&1
echo "graph exit $? $(date +%T)" >> "$OUT/done.txt"
for a in amend1:d3131920 amend2:2e587a17; do
  dir=${a%:*}; v=${a#*:}
  for r in ZL3b IT2a; do
    run t1228_distance_$v.py "$OUT/$dir" gate_$r gate $r; run t1228_distance_$v.py "$OUT/$dir" gate_${r}_--inner gate $r --inner
  done
done
echo "all done $(date +%T)" >> "$OUT/done.txt"
