## T384a (exploratory redesign): line ends on the fold side, leaf as the unit (voynich_20261028/data/ZL3b-n.txt)

The posted line-level rule failed its controls (pages cluster; see #28). Redesign after the Voynich rows had been printed once, so exploratory: single-panel leaves, paragraph lines except each paragraph's last, 2+ words; per leaf, precision-weighted mean over words-per-line strata (2-5 / 6-8 / 9+) of verso minus recto; D = weighted mean over leaves; null flips whole leaves (10000 draws).

### Controls: Latin Bible poured into the same lines (M1 = last word ends in m)

| Pour offset | Plain D | z | Planted q .045: D | z | Planted q .09: D | z |
|---|---:|---:|---:|---:|---:|---:|
| 0 | +0.042 | 2.53 | +0.080 | 4.68 | +0.110 | 4.91 |
| 90000 | +0.036 | 2.81 | +0.071 | 4.14 | +0.106 | 5.34 |
| 180000 | -0.002 | -0.17 | +0.030 | 1.95 | +0.083 | 4.22 |
| 270000 | -0.024 | -1.55 | +0.016 | 0.93 | +0.057 | 3.06 |
| 360000 | -0.014 | -0.94 | +0.024 | 1.57 | +0.051 | 3.04 |

- False alarms (plain |z| >= 1.96): 2/5. Planted effect detected (z >= 1.96): q .045 2/5 (mean planted rise +0.037), q .09 5/5 (rise +0.074).

### Voynich (exploratory)

| Measure | Layout | Leaves | Lines v / r | Raw v / r | D | 95% interval | z |
|---|---|---:|---|---|---:|---|---:|
| M1 ends in m | AB | 86 | 1432 / 1564 | 0.162 / 0.157 | +0.013 | -0.011 to +0.037 | 1.08 |
| M1 ends in m | A | 51 | 592 / 608 | 0.106 / 0.107 | +0.012 | -0.022 to +0.046 | 0.67 |
| M1 ends in m | B | 35 | 840 / 956 | 0.201 / 0.188 | +0.014 | -0.018 to +0.046 | 0.86 |
| M2 last-word shortening | AB | 86 | 1429 / 1556 | -0.324 / -0.255 | -0.054 | -0.206 to +0.098 | -0.69 |
| M2 last-word shortening | A | 51 | 590 / 603 | -0.142 / 0.058 | -0.193 | -0.454 to +0.068 | -1.45 |
| M2 last-word shortening | B | 35 | 839 / 953 | -0.452 / -0.453 | +0.027 | -0.159 to +0.214 | 0.29 |

Last glyph by side (A+B, same design):

| Last glyph | Raw v / r | D | z |
|---|---|---:|---:|
| `y` | 0.365 / 0.391 | -0.034 | -1.94 |
| `n` | 0.149 / 0.131 | +0.014 | 1.04 |
| `l` | 0.121 / 0.125 | -0.006 | -0.55 |
| `r` | 0.082 / 0.090 | -0.005 | -0.42 |
| `s` | 0.042 / 0.033 | +0.013 | 2.08 |
| `m` | 0.162 / 0.157 | +0.013 | 1.08 |
| `o` | 0.014 / 0.014 | +0.001 | 0.24 |