#!/bin/sh
# Replays T718's committed scripts into results/t1118/replay, at most 2 processes at nice 10.
# Usage: t1118_run.sh   (from anywhere; R and D override the research checkout and dl/)
S=$(cd "$(dirname "$0")" && pwd)
W=$(dirname "$S")
R=${R:-$HOME/Source/voynich-research}
D=${D:-$HOME/Source/voynich-log/dl}
OUT=$W/results/t1118/replay
RUN=$W/results/t1118/run.log
[ -e "$OUT" ] && { echo "$OUT exists" >&2; exit 1; }
mkdir -p "$OUT/logs"
cp "$W/results/t718/plan.md" "$W/results/t718/plan.sha256" "$OUT/"
export S R D OUT RUN

step() { # step NAME LOG CMD...
  n=$1; l=$2; shift 2; t=$(date +%s)
  "$@" > "$l" 2>&1; e=$?
  echo "$n exit=$e seconds=$(($(date +%s) - t)) end=$(date +%T)" >> "$RUN"
  return $e
}
py() { cd "$R" && nice -n 10 uv run -q --no-project --with numpy python -I -B "$@"; }

for rd in ZL3b IT2a; do
  (step "repro_$rd" "$OUT/logs/repro_$rd.log" py "$S/t689_hands.py" . "$D/bible" "$S" "$D" "$OUT" repro $rd)
done
(step pooled_check "$OUT/logs/pooled_check.log" py "$S/t718_explore.py" . "$D/bible" "$S" "$D")

for j in "ZL3b 1 A" "ZL3b 1 B" "ZL3b 3 B" "IT2a 3 B" "IT2a 1 A" "ZL3b 3 A" "IT2a 1 B" "IT2a 3 A"; do echo "$j"; done |
  xargs -P 2 -L 1 sh -c '
    t=$(date +%s)
    sh "$S/t718_calib.sh" "$R" "$D" "$OUT" "$0" "$1" "$2" > "$OUT/logs/calib_$0_$1_$2.log" 2>&1
    echo "calib_$0_$1_$2 exit=$? seconds=$(($(date +%s) - t)) end=$(date +%T)" >> "$RUN"'

(step expected "$OUT/logs/expected.log" py "$S/t718_expected.py" "$OUT")
step gates "$OUT/logs/gates.log" sh "$S/t718_run_gate.sh" "$R" "$D" "$OUT" "ZL3b IT2a" 2
for ph in observed explore; do
  for rd in ZL3b IT2a; do
    (step "score_${ph}_$rd" "$OUT/logs/score_${ph}_$rd.log" py "$S/t718_score.py" . "$D/bible" "$S" "$D" "$OUT" $ph $rd) &
  done
  wait
done
(step report "$OUT/logs/report.log" py "$S/t718_report.py" "$OUT")
echo "all done $(date +%T)" >> "$RUN"
