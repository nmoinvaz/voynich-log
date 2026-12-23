#!/bin/bash
# usage: t1357_grid.sh OUTDIR  (run from the research archive folder)
D=$HOME/w960; O=$1
REV="cap=10,later_skip=1,renorm=False,strict=True,para=start,ltok=letters"
run() { echo "$1|$2"; }
{
run reviewed_all "$REV"
run p_cap "cap=10"
run p_later_skip "later_skip=1"
run p_norenorm "renorm=False"
run p_strict "strict=True"
run p_parastart "para=start"
run p_latinletters "ltok=letters"
run r_no_cap "later_skip=1,renorm=False,strict=True,para=start,ltok=letters"
run r_no_later_skip "cap=10,renorm=False,strict=True,para=start,ltok=letters"
run r_no_norenorm "cap=10,later_skip=1,strict=True,para=start,ltok=letters"
run r_no_strict "cap=10,later_skip=1,renorm=False,para=start,ltok=letters"
run r_no_parastart "cap=10,later_skip=1,renorm=False,strict=True,ltok=letters"
run r_no_latinletters "cap=10,later_skip=1,renorm=False,strict=True,para=start"
} | xargs -P 4 -I{} bash -c 'n=${1%%|*}; o=${1#*|}; nice -n 10 python3 -I -B -u '$D'/scripts/t1357_recount.py '$D'/dl '$O'/$n.txt 2000 "$o" >/dev/null 2>'$O'/$n.err' _ {}
