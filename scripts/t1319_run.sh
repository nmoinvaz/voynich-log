#!/bin/sh
# Usage: sh scripts/t1319_run.sh RESEARCH_REPO DL OUT
set -e
here=$(dirname "$0")
python3 -I -B "$here/t1319_recount.py" "$2" "$3/blind" >/dev/null
python3 -I -B "$here/t1319_recount.py" "$2" "$3/judged" --judged >/dev/null
python3 -I -B "$here/t1319_recount.py" "$2" "$3/current_reader" --judged --set braces=keep >/dev/null
{
    python3 -I -B "$here/t1319_compare.py" "$here/.." "$2" "$3"
    python3 -I -B "$here/t1319_replay.py" "$1" "$2" "$3"
} | tr -d '\r' > "$3/summary.txt"
cat "$3/summary.txt"
