#!/bin/sh
# usage: t1043_run.sh WORKTREE
W=$1; R=$W/results/t1043/replay; D=$HOME/Source/voynich-log/dl; T=${TMPDIR:-/tmp}/t1043work
mkdir -p "$R/raw" "$T"; cd "$HOME/Source/voynich-research" || exit 1
run() {
  nice -n 10 python3.14 -I -B "$W/scripts/t380_reset_without_forms.py" . "$D/bible" "$T" "$D" \
    "voynich_20261028/data/$2.txt" "$R/t380_$2.md" > "$R/$1.log" 2>&1
  echo "$1 exit $?" >> "$R/done.txt"
}
run zl ZL3b-n & run it IT2a-n & wait
nice -n 10 python3.14 -I -B "$W/scripts/t1043_raw.py" "$R/raw/it_z.json" . "$D/bible" "$T" "$D" \
  voynich_20261028/data/IT2a-n.txt "$R/raw/t380_IT2a-n.md" > "$R/raw/it.log" 2>&1
echo "raw exit $?" >> "$R/raw/done.txt"
