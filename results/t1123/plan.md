# T1123 plan: replay of T452 (written before any replay run)

## What runs
T452's committed `scripts/t452_mix.py` and `scripts/t452_score.py`, unchanged, on this worktree
(origin/main fdeca2a4). Neither script, nor any helper it imports, has changed in a way T452 uses
since T452's commit 45c57fd6. No patched copy is needed.

Arguments: `REPO=~/Source/voynich-research` (ZL3b, Timm text), `BIBLES=~/Source/voynich-log/dl/bible`,
`DL=~/Source/voynich-log/dl` (Pliny), `WORK=$TMPDIR/t1123_work` (unused by T452),
`OUT=results/t1123/replay` (new; T452's caches are never read).

`scripts/t1123_run.sh` runs, with `nice -n 10 python3.14 -I -B -u`:

```
t452_mix.py   REPO BIBLES WORK DL OUT controls
t452_mix.py   REPO BIBLES WORK DL OUT texts:Base 452
t452_mix.py   REPO BIBLES WORK DL OUT texts:Italian 452|453|454
t452_mix.py   REPO BIBLES WORK DL OUT texts:German 452|453|454
t452_score.py REPO BIBLES WORK DL OUT 452 453 454
```

The 7 `texts` jobs run 2 at a time. Seeds and grid are those of T452. T452 kept no command file; the
job names, seeds and order are read from its log and cache file names and from the table in `t452.md`.

## Time
`scripts/t1123_time.py` (same argument order, last argument the scripts folder; prints only times):
load 0.6 s, one text measured in both layouts 2.0 s. About 28 such units, so about 1 minute in all.
The full replay runs; no subset.

## Solver
T452 calls no solver, so none is built.

## Compare
`scripts/t1123_compare.py`: byte compare of every file T452 wrote, every JSON value of the 7 caches and
`t452_scores.json`, every table cell of `t452.md` and `controls.md`, and each number in `REPORT.md`
and F548 recomputed from the replay. Python's hash seed is random under `-I`, and T452 ran on Linux.
A difference in the last float digits that leaves every reported number the same is listed and is not
decisive.
