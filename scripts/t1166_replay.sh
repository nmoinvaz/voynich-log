#!/bin/bash
# Usage: t1166_replay.sh SCRATCH_DIR (run from anywhere)
set -u
W=$(cd "$(dirname "$0")/.." && pwd)
S=$1
O=$W/results/t1166/replay
R=$HOME/Source/voynich-research
D=$HOME/Source/voynich-log/dl
mkdir -p "$S/L" "$S/ledger" "$O/rerun"
[ -e "$S/L/dl" ] || ln -s "$D" "$S/L/dl"
[ -e "$S/L/scripts" ] || ln -s "$W/scripts" "$S/L/scripts"
for f in tasks.csv findings.csv STRUCTURE.md; do git -C "$W" show "7b24ac2:$f" > "$S/ledger/$f" || exit 1; done
py() { nice -n 10 uv run -q --no-project --with numpy python -I -B "$@"; }
E=$W/early/2026-12-18-scratchpad
cd "$R" || exit 1
py "$W/scripts/t655_rerun.py" "$E/yn_facts.py" "$O/rerun/yn_facts.txt" "$S/L"; echo "exit $? yn_facts"
for n in cores margin_premise; do
  py "$W/scripts/t655_rerun.py" "$E/$n.py" "$O/rerun/$n.txt" . "$D/bible" "$W/scripts" "$D"; echo "exit $? $n"
done
cd "$W" || exit 1
py scripts/t655_build.py "$S/ledger" "$O"; echo "exit $? build"
py scripts/t483_apply.py "$O/corrections.csv" "$S/ledger" > "$O/dry_run.txt"; echo "exit $? dry_run"
py scripts/t483_apply.py "$O/corrections_beyond.csv" "$S/ledger" > "$O/dry_run_beyond.txt"; echo "exit $? dry_run_beyond"
mkdir -p "$S/today"
py scripts/t655_build.py . "$S/today"; echo "exit $? build_today (not decisive)"
