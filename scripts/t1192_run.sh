#!/bin/sh
# Usage: t1192_run.sh WORK [DATA]    WORK must not exist; run from the worktree root
set -u
[ $# -ge 1 ] || { echo "usage: $0 WORK [DATA]" >&2; exit 2; }
work=$1
data=${2:-$HOME/Source/voynich-log/dl}
root=$PWD
out=$root/results/t1192
[ ! -e "$work" ] || { echo "$work exists" >&2; exit 2; }
mkdir -p "$work/scripts" "$work/results/t813" "$out/replay" || exit 2
cp scripts/t790_phrase.py scripts/t813_variants.py scripts/t813_report.py "$work/scripts/" || exit 2
cp -R results/t790 "$work/results/" || exit 2
cd "$work" || exit 2
: > "$out/run.log"

step() {
    want=$1
    shift
    start=$(date +%s)
    nice -n 10 python3.14 -I -B "scripts/$@" >> "$out/stdout.log" 2>&1
    code=$?
    args=$(printf '%s ' "$@" | sed "s|$data|DATA|g")
    echo "python3.14 -I -B scripts/${args% }: exit $code (expected $want), $(($(date +%s) - start)) s" | tee -a "$out/run.log"
    [ "$code" -eq "$want" ]
}

: > "$out/stdout.log"
for v in V0 V1 V2 V3 V4
do
    step 0 t813_variants.py "$data" gate "$v" || exit 1
    step 0 t813_variants.py "$data" score "$v" || exit 1
done
step 0 t813_variants.py "$data" verify V0 V1 V2 V3 V4 || exit 1
step 0 t813_report.py || exit 1
step 1 t813_variants.py "$data" --mutate=gap || exit 1
cp -R results/t813/. "$out/replay/"
real=$(pwd -P)
sed "s|$real|WORK|g;s|$PWD|WORK|g" "$out/stdout.log" > "$work/stdout.tmp" && cp "$work/stdout.tmp" "$out/stdout.log"
