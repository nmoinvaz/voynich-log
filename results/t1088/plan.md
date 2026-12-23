# T1088 plan: replay T599 (written before the replay run)

Script: `scripts/t599_name_syllables.py`, unchanged since commit 19148a4a, as are the modules it imports.
Data: `~/Source/voynich-research/voynich_20261028/data/ZL3b-n.txt` (research checkout 816e49d8),
sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc.
No pool, no solver.

## Command

Run from the worktree. Seeds are fixed in the script (599, 5990, 5991). WORK is unused by the script.

```sh
nice -n 10 gtimeout 900 uv run -q --no-project --with numpy python -I -B scripts/t599_name_syllables.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible /private/tmp/claude-501/t1088w \
  ~/Source/voynich-log/dl results/t1088/replay
```

## Run time and scope

Timed step: load 0.1 s, 20 label-size null draws 0.03 s. Expected total under 1 minute. Full replay, no subset.

## Comparison

`scripts/t1088_check.py`: byte comparison of `t599.json`, `controls.json`, `label_joins.tsv` and `t599.svg` with
`results/t599/`. Then every number in `results/t599/t599.md` and row F674 against the replayed files. Numbers
the script does not write (dropped herbal pages) are counted separately from the same loader.

## Rule (issue 691)

Supported if every decisive number reproduces exactly or files are byte-identical. Refuted if a decisive number
differs. Undecided if the script cannot run.
