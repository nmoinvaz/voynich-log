# T999 plan (written before any replay output was read)

## Scope

Full replay, no subset. Inputs: `~/Source/voynich-research` at 816e49d8 (`voynich_20261028/data/ZL3b-n.txt`,
`IT2a-n.txt`), `~/Source/voynich-log/dl/bible/Latin.xml`, scripts from this worktree, unchanged.
Seeds are the scripts' own (`random.Random(384)`; surrogate seeds 0-4 and 100-104).

## Commands

`scripts/t999_run.sh`, from the worktree root. Each of the seven runs is

    nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/<script> \
      ~/Source/voynich-research ~/Source/voynich-log/dl/bible results/t999/replay ~/Source/voynich-log/dl \
      voynich_20261028/data/<T>-n.txt results/t999/replay/<out>.md [explore]

| Script | Transcriptions | Output |
|---|---|---|
| t384_fold_side.py | ZL3b, IT2a | fold_side_<T>.md |
| t384_memorized.py | ZL3b, IT2a | memorized_<T>.md |
| t384_ring_junction.py | ZL3b, IT2a | ring_junction_<T>.md |
| t384_ring_junction.py ... explore | ZL3b | ring_junction_ZL3b_exploratory.md |

## Line-level failed run

`fold_side_linelevel_ZL3b_failed.md` came from an earlier `main` that was never committed. The committed
script keeps its `test` function. `scripts/t999_fold_linelevel.py` will drive that function: `Random(384)`,
per pour offset the plain test then the planted test (q .045, 1000 draws), then the Voynich rows with 100
draws. The call order is a reconstruction. If every number matches, it counts as reproduced. If any differs,
that file is reported as not replayable (undecided for it), not as refuted.

## Expected time

One small step (fold side, ZL3b, 100 flips) took 38 s wall, 3.7 s CPU. All runs together: under 10 minutes.
Cap: 900 s per run.

## Comparison

The six table files are compared byte for byte. Every number in `fold_side.md`, `memorized.md`,
`ring_junction.md` and findings rows F395, F396, F397 is checked against the replayed tables. Verdict by the
rule in issue #602.
