#!/bin/bash
# usage: t1216_run.sh TREE   (TREE is a new scratch folder under /private/tmp/claude-501/)
# Clones the committed tree, without results/t743, into TREE and runs them there, unchanged, one process at a time.
set -u
W=$(cd "$(dirname "$0")/.." && pwd); T=$1
[ -e "$T" ] && { echo "$T exists"; exit 2; }
mkdir -p "$T/results/t743"
for x in "$W"/*; do [ "${x##*/}" = results ] || cp -Rc "$x" "$T/"; done
for x in "$W"/results/*; do
  case "${x##*/}" in t743|t1216) ;; *) cp -Rc "$x" "$T/results/" ;; esac
done
cp "$W/results/t743/notes.md" "$T/results/t743/"
py() { PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python "$@"; }
step() { local name=$1; shift; local t0=$(date +%s); "$@"; echo "$name exit $? $(($(date +%s) - t0))s" | tee -a "$T/steps.txt"; }
step units py -I -B "$T/scripts/t743_units.py"
for p in fixture hand2 regate "task t707" "task t668" "task t701" "task t712" "task t708" "task t724" "task t726" \
         "task t705" "task t721" "task t737" "task t662" "task t730"; do
  step "${p// /_}" "$T/scripts/t743_run.sh" $p
  tag=${p#task }; [ "$tag" = "$p" ] || tag=task_$tag
  grep -q ' exit 0 ' "$T/results/t743/done.$tag.txt" || { echo "$p failed; see $T/results/t743/$tag.log"; exit 1; }
done
step report py -s -B "$T/scripts/t743_report.py"
