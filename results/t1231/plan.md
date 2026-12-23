# T1231 plan: replay T798

Full replay, no subset. One small step (`t798_controls.py`) took 0.5 s, so the whole run is
expected to take under 1 minute of one process. Cap: 600 s.

No multiprocessing pool, no solver, no use of `t156_161.py`. Last solver commit:
73d38a1c. Old scripts are unchanged. `scripts/t1231_replay.py` imports
`t798_spans.py` and only redirects its CSV writer, so nothing is written under `results/t798/`.

Python: `nice -n 10 uv run -q --no-project --with numpy python -I -B`. numpy is needed because
`t783_comments` imports `t781_stars`, which imports it. `DL=~/Source/voynich-log/dl`.
The input checksums are verified by `t783_comments.sources`.

1. `scripts/t798_controls.py $DL` (expect exit 0, 51 moves)
2. `scripts/t798_controls.py $DL switch|glyph|drop` (each expected to fail)
3. `scripts/t1231_replay.py $DL` (seed Random(798), 2,000 draws, inside the old script)
4. `scripts/t1231_replay.py $DL pair` (expected to fail on the paired-page check)
5. `scripts/t1231_check.py`, written after the run: byte comparison of the CSVs with
   `results/t798/`, then the numbers in the old README and F892.

Decisive: the coverage, cut, match, agreement and interval numbers in `results/t798/` and F892.
