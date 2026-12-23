# T1120 · Replay of T713

**Supported.** The replayed `tables.md` and `t713.svg` are byte-identical to the committed T713 files.
The full run was replayed, with no subset. One rounded figure in findings row F803 is off by .001.

[Plan](plan.md) · [Replayed tables](replay/tables.md) · [Replayed graph](replay/t713.svg)

## Compared numbers

Logged values come from `results/t713/README.md` and `findings.csv` row F803. Replayed values come
from `replay/tables.md`, rounded to the logged precision. Intervals are 95%.

| Number | Logged | Replayed | Match |
|---|---|---|---|
| A GC−ZL, counts agree | +.0108 (−.0113 to +.0326) | +.0108 (−.0113 to +.0326) | yes |
| B GC−ZL, counts agree | +.0031 (−.0032 to +.0093) | +.0031 (−.0032 to +.0093) | yes |
| A GC−ZL, counts differ | +.0403 (+.0209 to +.0772) | +.0403 (+.0209 to +.0772) | yes |
| B GC−ZL, counts differ | +.0241 (+.0157 to +.0354) | +.0241 (+.0157 to +.0354) | yes |
| A interaction (README) | +.0295 (+.0064 to +.0691) | +.0295 (+.0064 to +.0691) | yes |
| A interaction (F803) | +.030 (+.006 to +.069) | +.029 (+.006 to +.069) | estimate no |
| B interaction | +.0210 (+.0109 to +.0331) | +.0210 (+.0109 to +.0331) | yes |
| A rejoined GC−ZL | +.0099 (−.0083 to +.0405) | +.0099 (−.0083 to +.0405) | yes |
| B rejoined GC−ZL | +.0160 (+.0087 to +.0252) | +.0160 (+.0087 to +.0252) | yes |
| A GC − split ZL | +.0106 (−.0045 to +.0388) | +.0106 (−.0045 to +.0388) | yes |
| B GC − split ZL | +.0148 (+.0079 to +.0221) | +.0148 (+.0079 to +.0221) | yes |
| A edited lines, splits | 165, 192 | 165, 192 | yes |
| B edited lines, splits | 516, 693 | 516, 693 | yes |
| A change in GC | −.0304 (−.0499 to −.0167) | −.0304 (−.0499 to −.0167) | yes |
| B change in GC | −.0081 (−.0146 to −.0025) | −.0081 (−.0146 to −.0025) | yes |
| A change in ZL | +.0297 (+.0154 to +.0487) | +.0297 (+.0154 to +.0487) | yes |
| B change in ZL | +.0093 (+.0047 to +.0163) | +.0093 (+.0047 to +.0163) | yes |
| Empty draws; ZL-different; GC-different | 0; 0; 0 | 0; 0; 0 | yes |
| Commonest final glyph, first part A, B | o, l | o, l | yes |
| Commonest final glyph, second part A, B | y, y | y, y | yes |
| Second-part ending categories | A y, iin; B y, edy and iin tied | A y 38, iin 30; B y 116, edy 81, iin 81 | yes |
| T709 tables reproduced | byte for byte | byte for byte (the script stops otherwise) | yes |
| Five deliberate faults | nonzero exit | exit 1 each | yes |
| Decision in A | spacing alone | spacing alone | yes |

## Disagreement with the text

`findings.csv`, row F803, gives the A interaction as +.030. The value is +0.029492
(`results/t713/tables.md`, row A Interaction, and the same line of the replay), which rounds to +.029.
It looks like a second rounding of the README's +.0295. The interval and the verdict do not change.

## Commands and exit codes

From the worktree root at 21334af5 plus the plan commit, with
`OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1` and
`run="nice -n 10 uv run -q --no-project --with numpy python -I -B"`.

| Command | Exit |
|---|---|
| `$run scripts/t713_splits.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl > results/t1120/replay/tables.md` | 0 |
| `cmp results/t713/tables.md results/t1120/replay/tables.md` | 0 |
| `$run scripts/t1120_t713_graph.py` | 0 |
| `cmp results/t713/t713.svg results/t1120/replay/t713.svg` | 0 |
| the splits command with `--mutate=cut`, `pair`, `zero`, `pages`, `tables` ([messages](replay/mutations.txt)) | 1 each |

The main run took 858 s wall and 183 s CPU ([timing](replay/time.txt)). Python 3.14.7, NumPy 2.5.5.

## Changed copies

`scripts/t1120_t713_graph.py` is `t713_graph.py` with the input and output folder set to
`results/t1120/replay`. All other scripts ran unchanged.

## Scope

This reruns the same code on the same data. It does not test the method or give an independent reading.
