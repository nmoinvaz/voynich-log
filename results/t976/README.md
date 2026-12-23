# T976: do edge-glyph junctions alone give T951's unrestricted likeness? (#579, exploratory)

**Control-failed.** The test could not detect planted word classes often enough: 6 of 20 texts in ZL3b and 9 of 20 in IT2a, where 16 were needed. The manuscript's 999 plants were not scored, and there is no p.

## Gate, committed before any scoring

| Gate | ZL3b | IT2a | Needs |
|---|---|---|---|
| Fit: excess MI, plants / manuscript | 1.019 | 1.004 | 1 +- .05 |
| Fit: largest line-edge share gap | .0049 | .0079 | at most .01 |
| Fit: excess MI, 60 / 30 sweeps | 1.000 | 1.000 | 1 +- .05 |
| False alarm: junction-only texts flagged | 1 of 20 | 1 of 20 | at most 2 |
| N added by classes (strength g) | .0070 (0.7) | .0080 (0.9) | at least .007 |
| Power: class texts flagged | 6 of 20 | 9 of 20 | at least 16 |

## Why the power gate failed

The planted effect was small against the spread of N, and the flag was strict.

| Quantity | ZL3b | IT2a |
|---|---|---|
| sd of N across junction-only texts | .0031 | .0040 |
| Class texts, N above their own plants' median | .0069 | .0087 |
| Plant maximum above plant median (the bar to clear) | .0084 | .0087 |

The refit does not absorb the classes: their N stays about the planted amount above the plants. The amount is about 2 sd, and beating all 99 plants takes about 2.5. The gate could hardly have passed. Its strength and bar were fixed before the spread was known, with no pilot.

## What the control rows already show

The gate 2 texts are draws from the manuscript's own fitted one-glyph model, so they amount to 20 manuscript plants per reading.

| N | ZL3b | IT2a |
|---|---|---|
| Junction-only texts, mean | .0142 | .0157 |
| Junction-only texts, maximum | .0210 | .0243 |
| Manuscript (seen before the design) | .0248 | .0253 |

This is not the filed p and makes no call. It does mean a later one-glyph test would not be blind.

## Not run

The two beside arms (two-unit junctions, near-copy weight) have no gate and were not run. Their values are still unseen. `t976_run.py DL results/t976 beside` runs them as filed.

## Files

`plan.md` and `plan.sha256` (before any run), `gate.csv`, `gate_summary.csv`, `verdict.txt`. The script is `scripts/t976_run.py`; it needs numpy and numba. The sampler matches the exact distribution on a four-word line (total variation .0073).
