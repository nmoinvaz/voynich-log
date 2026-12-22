# T986 plan: replay T524

Issue #589. Written before any replay output.

## Scope

Full replay, no subset: T524's controls, the ten texts (seeds 550 to 554 in A and B), their scores and the graph. Seeds and
settings are those in `scripts/t524_one_cipher.py`.

## Expected run time

`scripts/t986_time.py`, printing seconds only: setup 1.5 s, one A reader 1.5 s, one B text and score 4.4 s. About 25 jobs of
6 s or less, so under 5 minutes with one worker at load average 34 to 42. Under 1 hour, so no subset is declared. Caps: 1,800 s
for the main script, 600 s for the graph.

## Commands

From the worktree root, `W` a new scratch folder:

```sh
sh scripts/t986_replay.sh $W
```

It runs `scripts/t524_one_cipher.py` and `scripts/t524_graph.py`, both unchanged, with `REPO BIBLES WORK DL OUTDIR` =
`~/Source/voynich-research`, `~/Source/voynich-log/dl/bible`, `$W/work`, `~/Source/voynich-log/dl`, `$W/res/t524`.
`$W/res/t515` and `$W/res/t509` are links to the committed folders, which the script reads.

- `scripts/t986_run.py` holds the two-worker pool to one worker. If a number differs, the run is repeated with two workers.
- The main script uses `PYTHONHASHSEED=0 python -P -s -B`, as its usage line states, so not `-I`.

## Comparison

- Byte compare of `controls.md`, `t524.json`, `t524.svg`, the generated part of `t524.md` and the 20 text files with `results/t524/`.
  `t524.md` has a hand-written Reading section after the Verdict list that the script does not write. The graph footnote names
  the host.
- Every number in `t524.md` (including Reading and Exploratory) and in findings row F591.

## Verdict rule (from the issue)

supported if every decisive number in scope reproduces exactly (or files are byte-identical); refuted if one differs; undecided
if a script cannot run.
