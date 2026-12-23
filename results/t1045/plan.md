# T1045 plan: replay T379

Full replay, no subset. Written before any replay output.

## Commands

From the worktree root, `sh scripts/t1045_run.sh results/t1045/replay`, which runs for ZL3b-n and IT2a-n:

    nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t379_lead_in.py \
      ~/Source/voynich-research ~/Source/voynich-log/dl/bible SCRATCH ~/Source/voynich-log/dl \
      voynich_20261028/data/T.txt results/t1045/replay/t379_T.md

The script is unchanged: its own seed (379) and default 1000 draws. It has no pool, so no wrapper is needed.
T379 committed no run script; the arguments follow the script's usage line and the titles of its two result files.
numpy is loaded only because the imported modules need the environment used by earlier replays.

Inputs (sha256): ZL3b-n bf5b6d4a..., IT2a-n 7f27a8b0..., Latin.xml 5bba9f75....
No imported script has a commit after T379's results (903035fa).

## Run time

One small step (load, then 20 draws of one of the six measures) took 2.1 s of CPU and 14 s of wall time under load.
Expected: under 15 minutes for everything, under the 1 hour line. Cap: 1 hour.

## Numbers with no committed script

F392 also gives length-matched differences (sh +.13 / +.23, ch +.13 / +.13, "positive at every length") and mean lengths
(3.85 against 3.97 glyphs). These were post hoc and no script was committed.
`scripts/t1045_lenmatch.py` rebuilds them: strata by whole-word length in glyphs, weighted by line-initial count.
They are a reconstruction and do not enter the verdict.

## Verdict

By the issue's rule, on the two result files and the F392 numbers that T379's script prints.
