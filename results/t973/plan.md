# T973 plan: replay T335

Full replay, both layouts, no subset. The old script's seeds are fixed inside it (fit seeds 5 and 6, control 99, evaluation 7-11). Its
result file is stdout; its log is stderr. One process, one thread, `nice -n 10`.

Run from the worktree, with `R=~/Source/voynich-research`, `DL=~/Source/voynich-log/dl`, `W=` the worktree, and
`py() { nice -n 10 uv run -q --no-project --with numpy python -I -B "$@"; }`. For L in A, B:

    py scripts/t335_left_to_right.py $R $DL/bible $W/work $DL $L > results/t973/run/t335_$L.md 2> results/t973/run/t335_$L.log

`$W/work` is not created; the script only uses its parent to find `results/t241/German__W.json`. The arguments follow the script's usage
line (REPO BIBLES WORK DL LAYOUT); the old run's exact command line was not logged.

Timing step (`scripts/t973_time.py`, layout A, prints times only): setup 7 s, one generation 0.3 s, one scoring with `sep` 37 s. Expected
run time is about 4 minutes per layout, 10 minutes in all. Cap: 30 minutes per layout.

Comparison: every number in `results/t335.md` and in the F330 row of `findings.csv`; `cmp` of the four output files against
`results/t335_{A,B}.{md,log}`. Verdict by the rule in issue #576.
