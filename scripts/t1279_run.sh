#!/bin/sh
# usage: t1279_run.sh OUTDIR   (from ~/w882)
set -e
O=$1
nice -n 10 python3 -I -B scripts/t1279_recount.py dl results/t808 $O/pass1
nice -n 10 python3 -I -B scripts/t1279_pass2.py dl results/t808 $O/pass2 >/dev/null
nice -n 10 python3 -I -B scripts/t1279_merge.py dl results/t808 $O
