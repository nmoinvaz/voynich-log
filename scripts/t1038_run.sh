#!/bin/sh
# Runs T391's script unchanged into results/t1038/replay/. Usage: t1038_run.sh
# DATA and ARCHIVE override the download folder and the research archive.
wt=$(cd "$(dirname "$0")/.." && pwd)
data=${DATA:-$HOME/Source/voynich-log/dl}
archive=${ARCHIVE:-$HOME/Source/voynich-research}
out=$wt/results/t1038/replay
mkdir -p "$out"
cd "$archive" || exit 1
nice -n 10 python3.14 -I -B "$wt/scripts/t391_vowel_placement.py" . "$data/bible" "$wt/scripts" "$data" "$out/t391.md" > "$out/run.log" 2>&1
rc=$?
echo "exit $rc" >> "$out/run.log"
exit $rc
