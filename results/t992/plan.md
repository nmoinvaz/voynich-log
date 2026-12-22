# T992 plan: replay of T395

Scope: the full replay. No subset. One process at nice -n 10, no worker pool is used.

## Command

Run from the worktree root. `t395_slot_columns.py` is unchanged since 2d11f467 and uses its own seed (395).
Its arguments are `REPO BIBLES WORK DL OUT.md` (usage line).

    nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t395_slot_columns.py \
      ~/Source/voynich-research ~/Source/voynich-log/dl/bible /private/tmp/claude-501/t992_work \
      ~/Source/voynich-log/dl results/t992/replay/t395.md > results/t992/replay/run.log

## Expected run time

Small step: imports 0.1 s; parsing ZL and one 20-shuffle dependence measure on ZL B 1.8 s.
The full run has 12 such measures and the pair table: under 1 minute. Time cap: 20 minutes.

## Inputs

The research checkout at 816e49d8 (ZL3b-n.txt, IT2a-n.txt, the Timm text) and the Bible corpus in `dl/bible`
(Korean, Latin, Italian). No imported script has changed since 2d11f467.

## Comparison

Byte comparison of the output with `results/t395/t395.md` and `results/t395/run.log` (which ends in "exit 0"),
then every number in findings row F418 against the replayed output, at the row's rounding.
Decisive numbers: coverage, the table of D and S, the calibration line, the pair table and the verdict.
