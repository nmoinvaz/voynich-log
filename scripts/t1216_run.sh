#!/bin/bash
# usage: t1216_run.sh TREE   (TREE is a new scratch folder under /private/tmp/claude-501/)
# Copies T743's committed scripts and inputs into TREE and runs them there, unchanged, one process at a time.
set -u
W=$(cd "$(dirname "$0")/.." && pwd); T=$1
[ -e "$T" ] && { echo "$T exists"; exit 2; }
mkdir -p "$T/results/t743"
cp -R "$W/scripts" "$T/scripts"
for t in 662 668 701 705 707 708 712 721 724 726 730 732 736 737 739; do cp -R "$W/results/t$t" "$T/results/t$t"; done
cp "$W/results/t743/notes.md" "$T/results/t743/"
cp "$W/findings.csv" "$T/findings.csv"
py() { PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python "$@"; }
step() { local name=$1; shift; local t0=$(date +%s); "$@"; echo "$name exit $? $(($(date +%s) - t0))s" | tee -a "$T/steps.txt"; }
step units py -I -B "$T/scripts/t743_units.py"
for p in fixture hand2 regate "task t707" "task t668" "task t701" "task t712" "task t708" "task t724" "task t726" \
         "task t705" "task t721" "task t737" "task t662" "task t730"; do
  step "${p// /_}" "$T/scripts/t743_run.sh" $p
done
step report py -s -B "$T/scripts/t743_report.py"
