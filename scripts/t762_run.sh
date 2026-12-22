#!/bin/sh
# Usage: scripts/t762_run.sh unpatched|logged|rare|written|written-pf OUTDIR, or scripts/t762_run.sh check
set -e
root=$(cd "$(dirname "$0")/.." && pwd)
run() {
    nice -n 10 uv run -q --python python3.14 --with numpy python -I -B "$root/scripts/t762_rerun.py" \
        "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" "$HOME/Source/voynich-log/dl" "$@"
}
if [ "$1" = check ]; then run check; exit; fi
reading=$1 out=$2
mkdir -p "$out"
pids=
for script in t413d_page_head t413d2_page_head_parts t418a_recto_head t418f_recto_later_heads; do
    run "$reading" "$script" "$out/${script%%_*}.md" > /dev/null 2> "$out/${script%%_*}.log" & pids="$pids $!"
done
status=0
for pid in $pids; do wait "$pid" || status=1; done
run "$reading" t418b_head_by_section "$out/t418b.md" > /dev/null 2> "$out/t418b.log" || status=1
exit $status
