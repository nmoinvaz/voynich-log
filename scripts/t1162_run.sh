#!/bin/sh
# T1162: run T628's script unchanged into results/t1162/replay/. Usage: t1162_run.sh WORK
cd "$(dirname "$0")/.." || exit 1
work=${1:?work directory}
dl=$HOME/Source/voynich-log/dl
repo=$HOME/Source/voynich-research
out=results/t1162/replay
log=results/t1162/run.log
mkdir -p "$out" "$work" || exit 1
: > "$log"
for stage in controls explore; do
    start=$(date +%s)
    nice -n 10 python3.14 -I -B -u scripts/t628_local_parts.py "$repo" "$dl/bible" "$work" "$dl" "$out" "$stage" > "$work/$stage.stdout"
    code=$?
    echo "t628_local_parts.py $stage exit $code, $(($(date +%s) - start)) s" >> "$log"
    cmp "$work/$stage.stdout" "$out/$stage.md"
    echo "$stage stdout vs $stage.md cmp exit $?" >> "$log"
    [ "$code" -eq 0 ] || exit "$code"
done
