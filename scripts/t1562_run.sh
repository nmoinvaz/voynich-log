#!/usr/bin/env bash
# T1562 runs, one process at a time. Usage (from the worktree root): t1562_run.sh SCRATCH
set -u
S=$1
DL=../../voynich-log/dl
RS=../../voynich-research
O=results/t1562
run() { python3 -I -B scripts/t1562_recount.py "$DL" "$RS" "$@"; echo "exit=$? $*"; }

run "$O" > "$O/run.log" 2>&1
run "$S/second" > "$S/second.log" 2>&1
cmp "$O/recount.json" "$S/second/recount.json"; echo "cmp json exit=$?"

V=ZL,IT2a
L=Regimen,Bible,Pliny,Macer
run "$S/base200" --draws 200 --only $L,$V
for t in braces=delete comma=join tilde=split pages=all unit=char mfinal=keep mfinal=all; do
  run "$S/$t" --draws 200 --only $V --set $t
done
for t in latin=plain pour=stop; do
  run "$S/$t" --draws 200 --only $L --set $t
done
for t in 20-27 2-37 1-37; do
  run "$S/pliny=$t" --only Pliny --set pliny=$t
done
run "$S/pliny=20-27,pour=stop" --only Pliny --set pliny=20-27 --set pour=stop

args=()
for t in braces=delete comma=join tilde=split pages=all unit=char mfinal=keep mfinal=all latin=plain pour=stop; do
  args+=("$t@$S/$t/recount.json")
done
python3 -I -B scripts/t1562_compare.py --toggles "$S/base200/recount.json" "$O/toggles.csv" "${args[@]}"
echo "toggles exit=$?"
args=()
for t in 20-27 2-37 1-37 20-27,pour=stop; do args+=("pliny=$t@$S/pliny=$t/recount.json"); done
python3 -I -B scripts/t1562_compare.py --toggles "$O/recount.json" "$O/pliny.csv" "${args[@]}"
echo "pliny exit=$?"

python3 -I -B scripts/t1562_compare.py results/t387/t387.md "$O/recount.json" "$O/checks.csv"
echo "checks exit=$?"
python3 -I -B scripts/t1562_compare.py results/t387/t387.md "$O/recount.json" "$S/mutated.csv" --mutate
echo "negative control exit=$?"
