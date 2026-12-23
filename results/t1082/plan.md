# T1082 plan: replay T551

Written and committed before any replay run. Issue #685. Rule: the issue's.

## Scope

Full replay, no subset: the h .4 control, 25 texts (planted, fit and verdict) read and scored, the report and
the graph.

## Commands

From the worktree root. `R=~/Source/voynich-research`, `DL=~/Source/voynich-log/dl`, `WORK` a scratch folder,
`OUT=$PWD/results/t1082/replay/t551`. `results/t1082/replay/t533` and `t545` are symlinks to `results/`, which
the report and graph scripts read beside OUTDIR (not committed).

    PYTHONHASHSEED=0 OMP_NUM_THREADS=1 nice -n 10 python3.14 -P -s -B scripts/t551_a_same_deck.py \
        $R $DL/bible $WORK $DL $OUT $DL > $OUT/t551.log 2>&1
    PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B scripts/t551_report.py $R $DL/bible $WORK $DL $OUT
    PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B scripts/t551_graph.py $PWD/results/t1082/replay

`scripts/t1082_run.sh` runs these three and logs each exit code. No script is patched or wrapped. The old script
runs its own two-worker pools.

`python3.14 -I` is not used: the old script needs `PYTHONHASHSEED=0` and asserts that the environment is read.
No solver call and no numpy in the script chain.

## Expected time

Small step (`scripts/t1082_time.py`, times only): setup 0.8 s, one text made 0.9 s, measured 1.2 s, at load 14.
Full replay: a few minutes. Cap: 30 minutes.

## Versions

Python 3.14.10, Apple M5 Pro, macOS 27.2.1. Ledger origin/main 71f26db6. Research checkout 816e49d8.
Solver built at task start from solver commit 73d38a1c (not called by this replay). `VOYNICH_APPROX` unset.

Of the 100 scripts in the import chain, one differs from T551's branch (acc3afc): `scripts/data_graphs.py`, which
only draws the graph. A changed legend or host line in `t551.svg` is not a number.

## Compared

- `t551.json` (every value), `t551.md`, `controls.md`, `t551.svg`, `t551.log` (lines, order aside) against
  `results/t551/`.
- The four seed-720 files on main, and all 50 text and layout files against `acc3afc:results/t551/`.
- Every number in `t551.md`'s Reading section and in F628, recomputed from the replayed `t551.json`.
