# T1086 plan: replay T576

Written and committed before any replay run. Issue #689. Rule: the issue's.

## Scope

Full replay, no subset: the T535 control, all 70 texts (7 arms, A and B, seeds 860-864) read and scored, the report
and the graph.

## Commands

From the worktree root. `R=~/Source/voynich-research`, `DL=~/Source/voynich-log/dl`, `WORK` a scratch folder,
`OUT=$PWD/results/t1086/replay/t576`.

    PYTHONHASHSEED=0 OMP_NUM_THREADS=1 nice -n 10 python3.14 -P -s -B scripts/t576_open_concentration.py \
        $R $DL/bible $WORK $DL $OUT $DL > $OUT/run.log 2>&1
    PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B scripts/t576_report.py $OUT $R $DL/bible $DL

`scripts/t1086_run.sh WORK` runs both and logs each exit code and time in `results/t1086/replay/steps.log`.
No script is patched or wrapped. The old script runs its own pool of two workers.

`results/t1086/replay/t571` is a symlink to `results/t571`, which the report reads beside OUTDIR (not committed).

`python3.14 -I` is not used: the old script needs `PYTHONHASHSEED=0` and asserts that the environment is read.
No numpy. No script in the chain calls the solver.

## Expected time

Small step (`scripts/t1086_time.py`, prints times only, one r_beta1 B seed 860 text, load 16): setup 0.7 s,
generate 1.4 s, read 1.0 s, measure 1.9 s. About 5.7 s per text, so about 7 minutes of one process for 70 texts and
4 to 8 minutes on the clock with two workers. Under 1 hour, so no subset.

## Versions

Python 3.14.10, Apple M5 Pro, macOS 27.2.1. Ledger origin/main dcc0334b. Research checkout 816e49d.
Solver built from solver commit 73d38a1c (has 0edb968c; not called by this replay). `VOYNICH_APPROX` unset.

The 96 scripts in the import chain, `scripts/t576_report.py`, `scripts/data_graphs.py`, `results/t535/B_seed610.*`
and `results/t571/t571.json` are unchanged since T576's final commit (66bb3c7).

## Compared

- `t576.json` (every value), `t576.md`, `controls.md`, `t576.svg`, `run.log` (lines, order aside) against
  `results/t576/`. T576 ran on an Apple M5, so the graph's host footnote is expected to differ.
- All 70 text and layout files against `66bb3c7:results/t576/` (branch `agent/t576-open-concentration`), and the
  seven B seed 860 pairs against main's copies.
- The numbers in `results/t576/plan.md` (opening shares, ending counts), in `t576.md`'s Reading section and in F655,
  recomputed from the replay.
