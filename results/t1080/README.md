# T1080: replay of T563

**supported**

Every number in F641, the verdict, all six rho values and all 80 text and layout files reproduce exactly. t563.md and
controls.md are byte-identical. Full replay, no subset.

## What differs

Five floats in `t563.json` differ in the last digits (at most 7e-18). No logged or rounded number changes.

| Path | Logged | Replayed |
|---|---|---|
| voynich A t448 reset | 0.004943066178282843 | 0.004943066178282847 |
| A 0.0 780 t448 R | 0.05962961944736256 | 0.059629619447362565 |
| A 0.0 780 t448 edge | 0.08385917511504275 | 0.08385917511504276 |
| A 0.0 783 t448 reset | -0.007377646718029242 | -0.007377646718029248 |
| B 0.2 783 t448 reset | 0.006317102183487979 | 0.006317102183487977 |

R of A 0.0 780 is one of the rule's measures. The difference does not change its rank, so rho is identical. A
bit-for-bit reading of the rule would count these five; the verdict here rests on the logged numbers.

The same five values come out on Python 3.12.14 and 3.14.7 on this Mac (`floatcheck_py*.txt`). T563 ran on a Linux
sprite and the replay on macOS arm64, so a difference in the math library is the likely cause. That was not tested.

## Commands

From the worktree root, DL=~/Source/voynich-log/dl, OUT=results/t1080/replay, WORK a scratch folder under /private/tmp,
each at nice -n 10 with one worker. Python 3.14.7 (the version `uv run` picked), numpy available.

| Command | Exit |
|---|---:|
| `PYTHONHASHSEED=0 gtimeout 3600 uv run -q --no-project --with numpy python -P -s -B scripts/t1080_t563_inner_lift_rerun.py ~/Source/voynich-research $DL/bible $WORK $DL $OUT $DL > $OUT/run.log 2>&1` | 0 |
| `uv run -q --no-project --with numpy python -P -s -B scripts/t563_report.py $OUT` | 0 |
| `uv run -q --no-project python -P -B scripts/t1080_compare.py` | 0 |
| `PYTHONHASHSEED=0 uv run -q --no-project --python V --with numpy python -P -s -B scripts/t1080_floatcheck.py` (same six arguments, V 3.12 and 3.14) | 0 |

Scripts under `scripts/`:

- `t1080_t563_inner_lift_rerun.py`: copy of the T563 script with `Pool(2` changed to `Pool(1` in two places;
- `t1080_time.py`: the one-job timing for the plan;
- `t1080_compare.py`: writes `compare.csv` and the table below;
- `t1080_floatcheck.py`: recomputes the five differing floats.

The solver binary is not called. `-I` is not used because the T563 script asserts the environment is not ignored.

## Compared

The two "NO" rows are the five floats above.

| Compared | Logged | Replayed | Match |
|---|---|---|---|
| t563.json `controls`: values equal | 16 | 16 | yes |
| t563.json `runs`: values equal | 2040 | 2036 | NO |
| t563.json `final`: values equal | 8 | 8 | yes |
| t563.json `slot_controls`: values equal | 1 | 1 | yes |
| t563.json `voynich`: values equal | 60 | 59 | NO |
| t563.json `rho`: values equal | 8 | 8 | yes |
| t563.json `verdict_t448_edge`: values equal | 1 | 1 | yes |
| t563.json `verdict`: values equal | 1 | 1 | yes |
| t563.json: paths only in the replay | 0 | 0 | yes |
| t563.md bytes (sha256, first 12) | 51980153078c | 51980153078c | yes |
| controls.md bytes (sha256, first 12) | ae13f7e5b896 | ae13f7e5b896 | yes |
| run.log lines, order ignored | 67 | 67 | yes |
| seed 780 text and layout files on main, identical | 16 | 16 | yes |
| text and layout files on sprite/t563 at c84f101, identical | 80 | 80 | yes |
| F641 status (rule verdict `favored`) | favored | favored | yes |
| F641 rho B edge | .969 | .969 | yes |
| F641 rho B R | .969 | .969 | yes |
| F641 rho B split | .969 | .969 | yes |
| F641 rho A edge | .969 | .969 | yes |
| F641 rho A R | .969 | .969 | yes |
| F641 rho A split | .969 | .969 | yes |
| F641 seed/section/measure series rising at every step, of 30 | 30 | 30 | yes |
| F641 B median edge | +.236/+.302/+.350/+.409 | +.236/+.302/+.350/+.409 | yes |
| F641 B median R | .131/.169/.202/.243 | .131/.169/.202/.243 | yes |
| F641 B median split % | 21.9/29.4/34.6/40.7 | 21.9/29.4/34.6/40.7 | yes |
| F641 A median edge | +.118/+.195/+.253/+.326 | +.118/+.195/+.253/+.326 | yes |
| F641 A median split % | 14.7/20.8/26.4/35.0 | 14.7/20.8/26.4/35.0 | yes |
| F641 lowest reader % | 98.97 | 98.97 | yes |
| F641 Voynich B edge (+.250) | +.250 | +.250 | yes |
| F641 Voynich B split % (41.2) | 41.2 | 41.2 | yes |
| F641 p_h with B median edge nearest Voynich (0 to .05) | 0 or .05 | 0.0 | yes |
| F641 p_h with B median split nearest Voynich | 0.2 | 0.2 | yes |
| F641 B p_h .2 seed 780 edge excess | 0.41082767539500226 | 0.41082767539500226 | yes |
| F641 control B 0.0 680 byte-identical (lines, layout) | [True, True] | [True, True] | yes |
| F641 control A 0.0 680 byte-identical (lines, layout) | [True, True] | [True, True] | yes |
| F641 control B 0.1 750 byte-identical (lines, layout) | [True, True] | [True, True] | yes |
| F641 control A 0.1 750 byte-identical (lines, layout) | [True, True] | [True, True] | yes |
| diff_vs_t562.txt equals a fresh diff of the two scripts | True | True | yes |
