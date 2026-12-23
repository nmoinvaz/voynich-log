#!/bin/bash
# T972: run T414's scripts unchanged into results/t972/replay. Usage: t972_run.sh
W=$(cd "$(dirname "$0")/.." && pwd); cd "$W"
R=$HOME/Source/voynich-research; DL=$HOME/Source/voynich-log/dl; K=/private/tmp/claude-501/t972_work; OD=results/t972/replay
mkdir -p "$K" "$OD/logs"
run() { # name script args...
  local n=$1 s=$2; shift 2; local t=$SECONDS
  nice -n 10 gtimeout 7200 uv run -q --no-project --with numpy python -I -B "scripts/$s" "$@" > "$OD/logs/$n.log" 2> "$OD/logs/$n.err"
  echo "$n $s ${*//$HOME/~} exit=$? secs=$((SECONDS - t))" | tee -a "$OD/logs/exit.txt"
  git add results/t972/replay && git commit -qm "Add T972 replay output of step $n" && git push -q origin runs/i575-t972
}
A=("$R" "$DL/bible" "$K" "$DL")
run p12   t414_p12.py  "${A[@]}" $OD/raw
run p1b   t414_p1b.py  "${A[@]}" $OD/raw
run word1 t414_boot.py "${A[@]}" $OD/boot 1 ZL 20
run word2 t414_boot.py "${A[@]}" $OD/boot 1 IT2a 0
run word3 t414_boot.py "${A[@]}" $OD/boot 7,5,3 ZL,IT2a 0
run glyZL t414_boot.py "${A[@]}" $OD/boot 2,4,9,10 ZL 200
run glyIT t414_boot.py "${A[@]}" $OD/boot 2,4,9,10 IT2a 20
run seeds t414_t219_seeds.py "${A[@]}" $OD/t219_seeds.md
run bh    t414_bh.py   "${A[@]}" $OD
run gly68 t414_boot.py "${A[@]}" $OD/boot 6,8 ZL,IT2a 20
run report t414_report.py $OD
echo done >> "$OD/logs/exit.txt"
