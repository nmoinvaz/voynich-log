#!/bin/sh
# Usage: scripts/t796_run.sh OUTDIR [READING:SCRIPT]   (no job: eight producers under discard and current, then T123 under
# T785's two unpatched readings, 4 at a time; dl/ must hold bible/Vietnamese.xml and cantus/csv/chant.csv)
set -e
root=$(cd "$(dirname "$0")/.." && pwd)
out=$1
mkdir -p "$out"
ov=$HOME/Source/voynich-log/dl
if [ $# -eq 2 ]; then
    reading=${2%%:*}; s=${2#*:}
    mkdir -p "$out/$reading"
    t0=$(date +%s)
    rc=0
    case $reading in unpatched*) wrapper=t785_rerun.py ;; *) wrapper=t796_rerun.py ;; esac
    nice -n 10 uv run -q --python python3.14 --with numpy python -I -B "$root/scripts/$wrapper" \
        "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" "$ov" "$reading" "$s" \
        > "$out/$reading/$s.md" 2> "$out/$reading/$s.log" || rc=$?
    echo "$rc $(( $(date +%s) - t0 ))" > "$out/$reading/$s.done"
    exit 0
fi
for reading in discard current; do
    for s in t056_edge_lines t095_100_battery t109_112 t113_116 t117_122 t127_129_092 t138_141 t154_initials; do
        echo "$reading:$s"
    done
done > "$out/jobs.txt"
for reading in unpatched unpatched-discard; do echo "$reading:t123_126" >> "$out/jobs.txt"; done
xargs -P 4 -I{} "$0" "$out" {} < "$out/jobs.txt"
