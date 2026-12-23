#!/bin/sh
# usage: t1442_run.sh DL RESEARCH OUT_DIR   (run from the repository root)
set -e
py="nice -n 10 python3.14 -I -B"
mkdir -p "$3"
$py scripts/t1442_recount.py "$1" "$2" "$3/blind_keep.json" braces=keep
$py scripts/t1442_recount.py "$1" "$2" "$3/blind_delete.json" braces=delete
$py scripts/t1442_reviewed.py "$1" "$2" "$3/reviewed.json"
$py scripts/t1442_checks.py . "$3/reviewed.json" "$3"
