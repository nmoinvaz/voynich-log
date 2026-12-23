# T1092: replay of T622

Fixed before any replay run. Full replay, no subset.

- Worktree base: dcc0334b. Research checkout: 816e49d8. Python 3.14.7 2.5.5 (with numpy). Solver commit 73d38a1c; T622 does not call the solver.
- No multiprocessing pool in the script, so no wrapper or patched copy.
- One small step (one background, plant and test) took 0.13 s. Expected time for all three runs: under 2 minutes.

## Commands

From the worktree, with REPO=~/Source/voynich-research, DL=~/Source/voynich-log/dl and
PY="nice -n 10 uv run -q --no-project --with numpy python -I -B". Each run is capped at 1,800 s.

```sh
$PY scripts/t622_pages.py "$REPO" "$DL/bible" scripts "$DL" > results/t1092/replay/controls.tsv 2> results/t1092/replay/scores.txt
$PY scripts/t622_pages.py "$REPO" "$DL/bible" scripts "$DL" > results/t1092/replay/controls_2.tsv 2> results/t1092/replay/scores_2.txt
$PY scripts/t622_pages.py "$REPO" "$DL/bible" scripts "$DL" --mutate=swap-arms > results/t1092/replay/controls_mutate.tsv 2> results/t1092/replay/mutate.txt
```

Runs 1 and 2 must exit 0. Run 3 must stop before manuscript scoring (nonzero exit).

## Compared

controls.tsv byte for byte with results/t622/controls.tsv; every number in results/t622/t622.md
and F695 (totals, selected counts, excess, p, detection counts).
