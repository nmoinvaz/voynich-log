#!/bin/sh
# usage: t1019_run_all.sh W622_DIR   (run from anywhere; writes results/t1019/*)
set -e
W=$1; R="python3 -I -B $W/scripts/t1019_recount.py $W/dl/ivtff $W/results/t1019"
nice -n 10 $R pass1
nice -n 10 $R pass2 conv=code
nice -n 10 $R exp_tierev conv=code tie=rev
nice -n 10 $R exp_logD conv=code response=logD
nice -n 10 $R exp_std conv=code scale=std
nice -n 10 $R exp_cth conv=code glyph_digraphs=cth,ckh,cph,cfh,ch,sh
nice -n 10 $R exp_pairtok conv=code pair_count=tokens glyph_count=tokens
nice -n 10 $R exp_totaln conv=code n_for_cols=total
nice -n 10 python3 -I -B $W/scripts/t1019_checks.py $W/results/t918 $W/results/t1019
