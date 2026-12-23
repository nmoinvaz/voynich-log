# T1008: replay of T620

Fixed before any replay run. Rule and verdict words are those of issue #611.

## Scope

Full replay, no subset. One process at `nice -n 10`, no multiprocessing, stdlib only.
`scripts/t620_drift.py` runs unchanged with its own seeds (620) and draw counts. No patched copy
and no wrapper.

## Commands

From the worktree root. The arguments are those in `results/t620/README.md`. The third (`scripts`)
is the output directory of an imported module that writes only from its own `main`.

```sh
ARGS="$HOME/Source/voynich-research $HOME/Source/voynich-log/dl/bible scripts $HOME/Source/voynich-log/dl"
# 1: the logged command
nice -n 10 python3 -I -B scripts/t620_drift.py $ARGS > results/t1008/replay/t620.md
# 2: same under uv
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t620_drift.py $ARGS > results/t1008/replay/t620_uv.md
# 3: the no-plant mutant named in the old README; expected to stop before scoring
nice -n 10 python3 -I -B scripts/t620_drift.py $ARGS --mutate=no-plant > results/t1008/replay/mutant.txt
```

Each run is capped at 600 s with `gtimeout`.

## Expected time

One ZL3b-n load took 0.11 s and one 499-order test 0.02 s (no result printed). A full run has
about 80 such tests and two of 9,999 orders: under 1 minute.

## Comparison

`cmp` of each replayed table file against `results/t620/t620.md`, then every number in
`results/t620/README.md` and the F690 row against the replayed output. Numbers in the README
about page labels are checked against the transcription headers.

Input SHA-256 (files dated 2026-12-17, before T620):

| File | SHA-256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
