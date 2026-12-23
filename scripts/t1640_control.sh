#!/usr/bin/env bash
# usage: t1640_control.sh DL LOG PYTHON
export PATH="/usr/bin:$PATH" PYTHONHASHSEED=0
cd "$(dirname "$0")/.." || exit 1
"$3" -B -s scripts/t1640.py control "$1" > "$2" 2>&1
echo "control exit $?" >> "$2"
