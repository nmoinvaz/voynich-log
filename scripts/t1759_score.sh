#!/bin/sh
# The score, then the planted power through labels.
# Usage: t1759_score.sh DL OUT SCRATCH
set -eu
here=$(dirname "$0")
PYTHONHASHSEED=0 sh "$here/t1759_run.sh" score "$1" "$2" "$3"
echo "score exit 0"
PYTHONHASHSEED=0 sh "$here/t1759_run.sh" power "$1" "$2" "$3"
echo "power exit 0"
