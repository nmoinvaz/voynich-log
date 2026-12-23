# T1096 · Replay plan for T679

Written before any replay run. Scope is the full T679 run. No subset.

## Code and data

- Worktree of origin/main at 99be9b73. `scripts/t679_pairs.py` and the modules
  it imports are unchanged since the T679 results commit c1c278cf.
- `scripts/t1096_t679_pairs.py` is a sed copy with one changed line. `ROOT`
  points to `results/t1096/replay` instead of `results/t679`, so the script's
  temporary GC2a rendering is not created under the old results.
  `diff scripts/t679_pairs.py scripts/t1096_t679_pairs.py` shows it.
- No solver is used. No worker pool is used.
- Python 3.14.7 and numpy 2.5.5 through uv. T679 used a local venv
  (numpy 2.5.4 as that venv stands today).
- Data SHA-256, matching `results/t442/sources.md`: ZL3b-n bf5b6d4a, IT2a-n
  7f27a8b0 (research checkout 816e49d8), GC2a-n b09570cb.

## Commands

    nice -n 10 uv run -q --no-project --with numpy python -I -B \
      scripts/t1096_t679_pairs.py ~/Source/voynich-research \
      ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl \
      > results/t1096/replay/tables.md
    cmp results/t679/tables.md results/t1096/replay/tables.md

Then the same command three times with `--mutate=plant`, `--mutate=expected`
and `--mutate=rank`. Each must stop at its check.

Seeds are the script's own (679, 1679, 2679; 10,000 draws; 20 trials).

## Run time

Small step: ZL3b load 0.3 s, 200 shuffles 0.25 s, one 500-draw ranking batch
0.06 s. That projects to about 4 minutes in all. Cap: 40 minutes.

## Comparison

Every number in `results/t679/tables.md` (byte comparison), in
`results/t679/README.md` and in the F763 row of `findings.csv`.
"rerun here: tables identical" is checked by the same byte comparison. The
T822 and T819 follow-ons are outside the scope.
