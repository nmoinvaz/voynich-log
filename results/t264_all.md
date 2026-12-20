### Layout B: Voynich within-page curve D(24/96/240) 1.08/1.23/1.35, page style 5.69

- Control: English target (sigma 1.5, drift SD 2) recovered as sigma 0.75, drift SD 0.5 -> FAIL
- Fit to the Voynich curve: window width sigma 1, drift SD 3 tables (time constant 118 words)

Grid, D at 24/96/240 words (seed 5):

| sigma \ drift SD | 0.5 | 1 | 2 | 3 | 5 |
|---|---|---|---|---|---|
| 0.75 | 1.01/1.07/1.14 | 1.05/1.16/1.24 | 1.06/1.29/1.45 | 1.06/1.28/1.47 | 1.07/1.29/1.51 |
| 1 | 1.01/1.07/1.06 | 1.02/1.09/1.12 | 1.05/1.18/1.31 | 1.05/1.21/1.40 | 1.04/1.26/1.49 |
| 1.5 | 1.00/1.00/1.05 | 1.00/1.03/1.07 | 1.02/1.12/1.18 | 1.03/1.15/1.25 | 1.03/1.18/1.36 |
| 2 | 1.00/1.01/1.02 | 1.01/1.02/1.04 | 1.01/1.05/1.10 | 0.99/1.06/1.11 | 1.02/1.11/1.26 |
| 3 | 1.00/1.02/1.04 | 1.00/1.01/1.02 | 1.00/1.02/1.04 | 1.00/1.02/1.05 | 1.01/1.04/1.13 |

| Model | Misses per seed (of 18) | Mean | D 24/96/240 (mean) | Curve within 0.05 | Page style (mean) | Window move per 118 words | Most often missed |
|---|---|---:|---|---:|---:|---:|---|
| Smooth window (T250) | 0, 0, 0, 0, 0 | 0.0 | 1.00/1.00/1.02 | 0/5 | 1.18 | 0.03 tables | - |
| Wandering window, sigma 1, drift SD 3 | 6, 7, 7, 7, 6 | 6.6 | 1.06/1.23/1.30 | 2/5 | 2.79 | 2.74 tables | wordmi (5/5), shorten (5/5), halves (5/5), firstline (5/5), R (5/5) |

### T264 exploratory: wider windows with larger drift (B, seeds 7-8)

| Width sigma | Drift SD (tables) | D 24/96/240 | Page style | Misses of 18 | Missed |
|---:|---:|---|---:|---:|---|
| Voynich | - | 1.08/1.23/1.35 | 5.69 | - | - |
| 1.5 | 5 | 1.04/1.19/1.27 | 2.55 | 8.0 | R, drift, edge, firstline, halves, linestart, reset, shorten, wordmi |
| 2 | 5 | 1.03/1.14/1.21 | 1.94 | 4.5 | R, drift, edge, near, shorten, wordmi |
| 2 | 8 | 1.05/1.19/1.29 | 2.39 | 7.5 | R, drift, edge, firstline, halves, reset, shorten, wordmi |
| 3 | 8 | 1.03/1.11/1.14 | 1.82 | 3.5 | drift, edge, near, shorten, wordmi |
| 3 | 12 | 1.04/1.15/1.22 | 2.14 | 6.5 | R, drift, edge, firstline, halves, shorten, wordmi |
