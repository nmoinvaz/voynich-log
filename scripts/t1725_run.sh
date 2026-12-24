#!/bin/sh
# usage: t1725_run.sh WORKTREE RUN_DIR HASHSEED   (run from the archive root; WORK=WORKTREE/scripts, DL=WORKTREE/dl)
W=$1; R=$2; H=$3; mkdir -p "$R"
S=$W/scripts/t1725_recount.py; A=". $W/dl/bible $W/scripts $W/dl"
seq 0 3 | PYTHONHASHSEED=$H xargs -P4 -I{} sh -c "nice -n 10 python3 -B -u $S $A $R gate {} 4 > $R/gate_log_{}.txt 2>&1; echo exit \$? >> $R/gate_log_{}.txt"
seq 0 5 | PYTHONHASHSEED=$H xargs -P4 -I{} sh -c "nice -n 10 python3 -B -u $S $A $R arms {} 6 > $R/arms_log_{}.txt 2>&1; echo exit \$? >> $R/arms_log_{}.txt"
PYTHONHASHSEED=$H nice -n 10 python3 -B $W/scripts/t1725_report.py $R $R/rep $W/results/t966 > $R/report_log.txt 2>&1; echo exit $? >> $R/report_log.txt
