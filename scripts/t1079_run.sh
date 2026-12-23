#!/bin/sh
# T1079: replay T582's check, run and final modes into results/t1079/replay
cd "$(dirname "$0")/.." || exit 1
work=${1:?usage: t1079_run.sh WORKDIR}
out=results/t1079/replay
for mode in check run final; do
    start=$(date +%s)
    nice -n 10 python3.14 -I -B scripts/t1079_wrap.py "$HOME/Source/voynich-research" \
        "$HOME/Source/voynich-log/dl/bible" "$work" "$HOME/Source/voynich-log/dl" "$out" "$mode" \
        > "$out/$mode.log"
    code=$?
    echo "$mode exit $code seconds $(($(date +%s) - start))" | tee -a "$out/steps.log"
    [ "$code" -eq 0 ] || exit "$code"
done
