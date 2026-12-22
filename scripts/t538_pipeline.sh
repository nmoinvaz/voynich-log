#!/bin/sh
# t538_pipeline.sh W D R WORKERS: T423's word-halves pipeline at T447's chosen budget, run from voynich-research
W=$1; D=$2; R=$3; N=$4
run() {
  VOYNICH_INIT_NOISE=0.001 nice -n 10 python3 -I -B "$W/scripts/t423_halves_solve.py" . "$D/bible" "$W/scripts" "$D" "$R" "$N" "$1" 1000000 128 > "$R/$1.log" 2>&1
  e=$?; echo "$1 exit $e" >> "$R/done.txt"; [ $e -eq 0 ] || exit $e
}
run naibbe
python3 -I -B -c '
import collections, json, statistics, sys
by = collections.defaultdict(list)
for l in open(sys.argv[1]): r = json.loads(l); by[r["seg"]].append(r["acc"])
best = max(statistics.median(v) for v in by.values())
print("naibbe best median %.3f" % best); sys.exit(0 if best >= .60 else 3)' "$R/naibbe.jsonl" >> "$R/done.txt" || { run report; echo "control-failed: Voynich not scored" >> "$R/done.txt"; exit 0; }
for p in control voynich timm report; do run $p; done
