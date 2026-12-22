#!/bin/sh
# Usage: scripts/t785_run.sh unpatched|rare OUTDIR [JOB...]   (no JOB: every job, 4 at a time)
set -e
root=$(cd "$(dirname "$0")/.." && pwd)
reading=$1 out=$2
shift 2
mkdir -p "$out"
ov=${TMPDIR:-/tmp}/t785_dl
mkdir -p "$ov/cantus/csv"
for e in "$HOME"/Source/voynich-log/dl/*; do [ -e "$ov/$(basename "$e")" ] || ln -s "$e" "$ov/"; done
[ -f "$ov/cantus/csv/chant.csv" ] || echo "genre_id,volpiano,full_text_manuscript" > "$ov/cantus/csv/chant.csv"
export reading out root ov
job() {
    j=$1
    py() {
        nice -n 10 uv run -q --python python3.14 --with numpy python -I -B "$root/scripts/t785_rerun.py" \
            "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" "$ov" "$reading" "$@"
    }
    t0=$(date +%s)
    case $j in
        t086) py t086_087_line_shape > "$out/t086.md" 2> "$out/t086.log" ;;
        t123) py t123_126 > "$out/t123.md" 2> "$out/t123.log" ;;
        t127) py t127_129_092 > "$out/t127.md" 2> "$out/t127.log" ;;
        t156) py t156_161 > "$out/t156.md" 2> "$out/t156.log" ;;
        t201) py t201_205 > "$out/t201.md" 2> "$out/t201.log" ;;
        t294) py t294_catchwords > "$out/t294.md" 2> "$out/t294.log" ;;
        t363) py t363_cribs "$out/t363" 1 screen > "$out/t363.md" 2> "$out/t363.log" ;;
        t365) py t365_paragraph_formulas > "$out/t365.md" 2> "$out/t365.log" ;;
        t373) py t373_herbal_names "$out/t373.md" > "$out/t373.stdout" 2> "$out/t373.log" ;;
        t413f) py t413f_head_decline "$out/t413f.md" > /dev/null 2> "$out/t413f.log" ;;
        t386_*) s=${j#t386_}
            for tr in ZL3b-n IT2a-n; do
                py "t386_$s" "$tr.txt" "$out/t386_${s}_$tr.md" > /dev/null 2> "$out/t386_${s}_$tr.log"
            done ;;
        *) echo "unknown job $j" >&2; exit 2 ;;
    esac
    echo "$(( $(date +%s) - t0 ))" > "$out/$j.done"
}
if [ $# -gt 0 ]; then
    for j in "$@"; do job "$j"; done
    exit 0
fi
export -f job 2>/dev/null || true
for j in t086 t123 t127 t156 t201 t294 t363 t365 t373 t413f t386_ab_ends t386_abab t386_two_keys t386_galen_slot t386_planet_cycle t386_copy_runs; do
    echo "$j"
done | xargs -P 4 -I{} "$0" "$reading" "$out" {}
