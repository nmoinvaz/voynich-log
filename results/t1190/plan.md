# T1190 plan: replay T807

Issue 793. Written before any replay output. Verdict rule as in the issue.

## Commands

Scripts `scripts/t807_{branches,units,findings}.py`, unchanged, with the arguments of
`results/t807/README.md`. No wrapper, no worker pool, no solver (no `anneal` call, so no solver build).

    export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
    for s in branches units findings; do
      nice -n 10 uv run -q --no-project --with numpy python -I -B <tree>/scripts/t807_$s.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
    done

The scripts write beside themselves, so each tree is a `git archive` copy under `/private/tmp`
holding `scripts`, `tasks.csv`, `findings.csv` and `results/{t763,t783,t792,t748,t442}`.
`results/t807` is never touched.

## Two trees

- Current: origin/main. `t807_findings.py` asserts a ledger of 894 findings, so it is expected
  to stop there. Recorded, not scored.
- Frozen: `48fab421` (the freeze T807 names, 894 findings) plus the three T807 scripts from
  origin/main. This is the scored run; the old README asks for this frozen ledger. The raw data
  in `dl` and the research checkout are the current ones.

## Scope

Full replay, no subset: all 15 CSV files and the five deliberate-failure checks of the old README.
Every file is compared byte for byte with `results/t807`, and the README and F897 numbers are
compared with the replayed files.

## Run time

Measured on one small step (load and baseline 0.6 s, setup 0.7 s, 20 variants 3.2 s): about
820 variants in each of two modes, so roughly 5 minutes for `units` and under 10 minutes for a
tree. Cap: 3,000 s per script.

No drift rho or p is involved. Solver commit: not used.
