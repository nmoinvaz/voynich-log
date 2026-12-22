# T984 replay plan (T330)

Scope: the full run, no subset. All 11 rows of results/t330.md, the three control and verdict lines, and F339.

Command, from the worktree root:

    nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B scripts/t330_margin_word.py \
      ~/Source/voynich-research ~/Source/voynich-log/dl/bible "$PWD/work" ~/Source/voynich-log/dl results/t984/t330.md \
      > results/t984/t330.log

- Script, seeds (330, plant 331) and permutations (2000) are unchanged. No copy or wrapper; no multiprocessing.
- "$PWD/work" only sets where the script reads results/nulls/t331_*.json; nothing is written there.
- numpy is added for imported modules. Python 3.14, as logged in the issue for T330.
- Every imported script and the six null files are unchanged since 3fd796e, the commit T330 ran.
- Timing step: T.build for A+B 0.5 s; test() with 20 permutations on A+B 1.7 s. Expected full run about 20 minutes, time cap 1 hour.
- Compare: diff t330.md and t330.log with results/t330.md and results/t330.log, then F339 against the replayed rows.
