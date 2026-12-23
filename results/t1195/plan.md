# T1195 plan: replay T859 on its own committed scripts

Issue #798. Rule: the issue's, unchanged. Base: origin/main at 58c79541.

## Scripts and inputs

- `scripts/t859_surprisal.py`, unchanged. Arguments: REPO DL OUTDIR STEP.
- REPO is `~/Source/voynich-research` (commit 816e49d), DL is `~/Source/voynich-log/dl`.
- `scripts/t1195_graph.py`: `t859_graph.py` with one sed change, the `OUT` line, so the chart is written under `results/t1195/replay/` and not over T859's.
- `scripts/t1195_run.sh`: wrapper with the commands, run order and process limit.
- `scripts/t1195_time.py`: timing only.
- The script calls no solver and does not import `t156_161.py`, so no drift value and no solver build apply.
- `score` reads `results/t859/plan.md` and `plan.sha256` (read only).

Inputs, sha256:

    7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5  voynich_20261028/data/IT2a-n.txt
    bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc  voynich_20261028/data/ZL3b-n.txt

## Commands

`scripts/t1195_run.sh`. Each is `nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B` (Python 3.14.10, numpy 2.5.5), at most two at once, seeds as built into the script (`859:{label}`):

| step | arguments after REPO DL OUT | expected exit |
|---|---|---|
| reader, nullsd | `reader`, `nullsd` | 0 |
| gates, four cells | `gates 0` to `gates 3` | 0 |
| refuted gate again, as T859 did | `gates 0:ref` to `gates 3:ref` | 0 |
| controls | `controls 0/4` to `controls 3/4` | 0 |
| determinism, into `replay/det` | `controls 0/4`, `gates 0` | 0 |
| merge | `merge` | 0 |
| score | `score` | 1 (refuses on the failed control; no manuscript rho_c) |
| chart | `t1195_graph.py` | 0 |

`determinism.csv` is not written by any T859 script. The wrapper writes T859's two rows only if both `cmp` checks pass.

## Run time

Measured (`t1195_time.py`): 10 tests of 10,000 permutations 0.37 s on the largest cell; 1,000 bootstrap draws 1.15 s; 11 tests of one Bible stretch 0.20 to 0.32 s. That gives about 2 minutes per gate cell and 2 minutes for all controls, under 20 minutes of one process. **Full replay, no subset.**

## Scope

Compared: every file in `results/t859/` that the committed scripts produce (byte for byte), the numbers in its README and in F945.

Not reproducible from committed code, so not decisive: `logs/gates_first_merge.csv`, the refuted rows of `logs/ref_first/`, and the README's and plan's values from before the calibration fix. Their law, reverse and scramble rows are compared.

Files over 100 kB (`gates_*.csv`) are not committed; `replay/texts.sha256` lists them.
