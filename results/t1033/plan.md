# T1033 plan: replay of T377 (F385)

Written before any replay run.

## Commands

`scripts/t1033_run.sh` runs the committed script unchanged, once per transcription, one process at `nice -n 10`, capped at 4 h each:

```
python -I -B scripts/t377_paragraph_end_forms.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible \
  /private/tmp/claude-501/t1033-work ~/Source/voynich-log/dl voynich_20261028/data/{ZL3b,IT2a}-n.txt \
  results/t1033/replay/t377_{ZL3b,IT2a}-n.md
```

Python via `uv run --no-project --with numpy`. The seed is `random.Random(377)` and NPERM is the default 500, both inside the script. No sed-patched copy and no pool wrapper are needed.

## Timing

`scripts/t1033_time.py` prints times only. Load took 2.8 s. Ten shuffle draws of the ZL3b A+B row took 0.98 s CPU and 18.6 s wall at a load average near 470.

The full replay is 2 transcriptions x 5 rows x 500 draws, about 8 min of CPU at most. That is under 1 h of one process, so the full replay runs and no subset is declared. Wall time depends on the shared load and could reach about 3 h.

## Scope and comparison

- Byte comparison of the two `.md` files, `zl.log`, `it.log` and `done.txt` against `results/t377/`.
- Every number in findings row F385.
- Verdict by the issue's rule.

## Inputs

- Research checkout at 816e49d8. SHA-256: ZL3b-n `bf5b6d4a...`, IT2a-n `7f27a8b0...`.
- T377 was committed before `scripts/t375_final_forms.py` was changed (da176f21). The replay uses the current file. T377 calls its `model`, `excess`, `shuffled`, `corr` and `pairing`.
