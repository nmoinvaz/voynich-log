#!/bin/bash
# usage: t750_run.sh fixture|gate|score|report|after [READING] [--mutate=NAME]
S=$(cd "$(dirname "$0")" && pwd); OUT=$S/../results/t750
R=~/Source/voynich-research; D=~/Source/voynich-log/dl
mkdir -p "$OUT"
tag="$1${2:+_$2}"
script=t750_length.py
if [ "$1" = after ]; then script=t750_after.py; fi
(cd "$R" && PYTHONHASHSEED=0 nice -n 10 uv run -q --no-project --python ~/.local/bin/python3.14 --with numpy==2.3.5 \
    python -P -s -B "$S/$script" . "$D/bible" "$S" "$D" "$OUT" "$@") > "$OUT/$tag.log" 2>&1
status=$?
echo "$tag exit $status"
exit $status
