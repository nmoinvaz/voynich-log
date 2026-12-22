#!/bin/bash
# usage: t743_run.sh PHASE [ARG]   (fixture | hand2 | regate | task NAME | all); done file is done.PHASE[_ARG].txt
S=$(cd "$(dirname "$0")" && pwd); R=~/Source/voynich-research; D=~/Source/voynich-log/dl; OUT=$S/../results/t743
mkdir -p "$OUT"
if [ "$1" = all ]; then
  # slowest first, four at a time
  printf '%s\n' "task t707" "task t668" "task t701" "task t712" "regate" "task t708" "task t724" "task t726" "task t705" \
    "task t721" "task t737" "task t662" "task t730" | xargs -P4 -I{} bash -c '"$0" $1' "$S/t743_run.sh" {}
  exit
fi
tag="$1${2:+_$2}"
(cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy python -P -s -B "$S/t743_gate.py" . "$D/bible" "$S" "$D" "$OUT" "$@") > "$OUT/$tag.log" 2>&1
echo "$tag exit $? $(date +%T)" >> "$OUT/done.$tag.txt"
