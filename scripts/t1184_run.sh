#!/bin/sh
# Usage: scripts/t1184_run.sh OUTDIR WORKDIR
# Runs T785's scripts unchanged, one job at a time. WORKDIR holds the temporary dl overlays.
set -x
cd "$(dirname "$0")/.." || exit 1
out=$1 work=$2
jobs="t086 t123 t127 t156 t201 t294 t363 t365 t373 t413f t386_ab_ends t386_abab t386_two_keys t386_galen_slot t386_planet_cycle t386_copy_runs"
export TMPDIR="$work/tmp"
mkdir -p "$TMPDIR"
run() {  # one job per call: t785_run.sh stops at the first job that fails
    r=$1 o=$2; shift 2
    for j in "$@"; do scripts/t785_run.sh "$r" "$o" "$j"; echo "exit $? : t785_run.sh $r $j"; done
}
for r in unpatched rare; do run "$r" "$out/$r" $jobs; done
for r in unpatched-discard rare-discard; do run "$r" "$out/$r" t123 t127; done

direct() {
    nice -n 10 uv run -q --python python3.14 --with numpy python -I -B scripts/t785_rerun.py \
        "$HOME/Source/voynich-research" "$HOME/Source/voynich-log/dl/bible" "$TMPDIR/t785_dl" "$@"
}
mkdir -p "$out/posthoc"
for r in unpatched rare; do
    direct "$r" t785_heads "$out/heads_$r.json"; echo "exit $? : heads $r"
    s=unpatched; [ "$r" = rare ] && s=rare
    direct "$r" t785_planet_posthoc ZL3b-n.txt "$out/posthoc/planet_ZL_$s.md" \
        > "$out/posthoc/planet_ZL_$s.out" 2> "$out/posthoc/planet_ZL_$s.log"; echo "exit $? : posthoc $r"
done

# same T127 runs with Vietnamese.xml left out of the overlay, as when T785 ran
export TMPDIR="$work/tmp_novn"
mkdir -p "$TMPDIR/t785_dl/bible"
for f in "$HOME"/Source/voynich-log/dl/bible/*; do
    n=$(basename "$f")
    [ "$n" = Vietnamese.xml ] || [ -e "$TMPDIR/t785_dl/bible/$n" ] || ln -s "$f" "$TMPDIR/t785_dl/bible/$n"
done
for r in unpatched rare unpatched-discard rare-discard; do run "$r" "$out/novn/$r" t127; done
