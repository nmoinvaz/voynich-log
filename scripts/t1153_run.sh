#!/bin/sh
# T1153: run T516's script unchanged into results/t1153/replay/. Usage: t1153_run.sh WORK
set -u
cd "$(dirname "$0")/.." || exit 1
work=${1:?work directory}
dl=$HOME/Source/voynich-log/dl
repo=$HOME/Source/voynich-research
out=results/t1153/replay
mkdir -p "$out" "$work"
log=results/t1153/run.log
start=$(date +%s)
nice -n 10 python3.14 -I -B scripts/t516_abugida_groups.py "$repo" "$dl/bible" "$work" "$dl" "$out" > "$work/stdout.md"
code=$?
echo "t516_abugida_groups.py exit $code, $(($(date +%s) - start)) s" > "$log"
cmp "$work/stdout.md" "$out/t516.md"; echo "stdout vs t516.md cmp exit $?" >> "$log"
(cd "$out" && shasum -a 256 control_*.lines.jsonl) > results/t1153/replay/texts.sha256
exit $code
