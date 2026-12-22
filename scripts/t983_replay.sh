#!/bin/sh
# t983_replay.sh: replay T580 into results/t983/replay/t580, run from the worktree root
B=$PWD/results/t983/replay
OUT=$B/t580
mkdir -p "$OUT"
for t in t572 t579; do [ -e "$B/$t" ] || ln -s "$PWD/results/$t" "$B/$t"; done
R=$HOME/Source/voynich-research BIB=$HOME/Source/voynich-log/dl/bible DL=$HOME/Source/voynich-log/dl
export PYTHONHASHSEED=0
: > "$OUT/run.log"
for s in controls grid verdict; do
  nice -n 10 perl -e 'alarm shift; exec @ARGV' 2400 python3 -P -s -B scripts/t983_run.py scripts/t580_soft_cap_run_on.py \
    "$R" "$BIB" "$PWD/scripts" "$DL" "$OUT" "$DL" $s >> "$OUT/run.log" 2>&1
  e=$?; echo "stage $s exit $e" | tee -a "$OUT/run.log"; [ $e -eq 0 ] || exit $e
done
cp results/t580/reading.md "$OUT/reading.md"
nice -n 10 python3 -P -s -B scripts/t580_report.py "$OUT" "$R" "$BIB" "$DL" > "$OUT/report.log" 2>&1
e=$?; echo "report exit $e"; exit $e
