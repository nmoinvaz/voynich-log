## T384a (exploratory redesign): line ends on the fold side, leaf as the unit (voynich_20261028/data/IT2a-n.txt)

The posted line-level rule failed its controls (pages cluster; see #28). Redesign after the Voynich rows had been printed once, so exploratory: single-panel leaves, paragraph lines except each paragraph's last, 2+ words; per leaf, precision-weighted mean over words-per-line strata (2-5 / 6-8 / 9+) of verso minus recto; D = weighted mean over leaves; null flips whole leaves (10000 draws).

### Controls: Latin Bible poured into the same lines (M1 = last word ends in m)

| Pour offset | Plain D | z | Planted q .045: D | z | Planted q .09: D | z |
|---|---:|---:|---:|---:|---:|---:|
| 0 | +0.033 | 2.36 | +0.069 | 4.27 | +0.101 | 5.42 |
| 90000 | +0.005 | 0.28 | +0.040 | 2.29 | +0.071 | 3.42 |
| 180000 | +0.007 | 0.44 | +0.040 | 2.48 | +0.087 | 3.85 |
| 270000 | -0.002 | -0.14 | +0.032 | 2.29 | +0.082 | 4.24 |
| 360000 | +0.006 | 0.38 | +0.045 | 2.80 | +0.071 | 4.33 |

- False alarms (plain |z| >= 1.96): 1/5. Planted effect detected (z >= 1.96): q .045 5/5 (mean planted rise +0.036), q .09 5/5 (rise +0.073).

### Voynich (exploratory)

| Measure | Layout | Leaves | Lines v / r | Raw v / r | D | 95% interval | z |
|---|---|---:|---|---|---:|---|---:|
| M1 ends in m | AB | 86 | 1420 / 1549 | 0.172 / 0.168 | +0.015 | -0.013 to +0.043 | 1.04 |
| M1 ends in m | A | 51 | 584 / 600 | 0.115 / 0.120 | +0.009 | -0.037 to +0.054 | 0.38 |
| M1 ends in m | B | 35 | 836 / 949 | 0.212 / 0.198 | +0.019 | -0.017 to +0.054 | 1.03 |
| M2 last-word shortening | AB | 86 | 1417 / 1542 | -0.435 / -0.383 | -0.014 | -0.162 to +0.135 | -0.18 |
| M2 last-word shortening | A | 51 | 582 / 596 | -0.227 / -0.089 | -0.083 | -0.318 to +0.153 | -0.69 |
| M2 last-word shortening | B | 35 | 835 / 946 | -0.580 / -0.568 | +0.025 | -0.168 to +0.218 | 0.25 |

Last glyph by side (A+B, same design):

| Last glyph | Raw v / r | D | z |
|---|---|---:|---:|
| `y` | 0.365 / 0.390 | -0.036 | -2.17 |
| `n` | 0.147 / 0.129 | +0.015 | 1.04 |
| `l` | 0.123 / 0.125 | +0.000 | 0.03 |
| `r` | 0.082 / 0.087 | -0.005 | -0.42 |
| `s` | 0.042 / 0.033 | +0.011 | 1.69 |
| `m` | 0.172 / 0.168 | +0.015 | 1.06 |
| `o` | 0.013 / 0.014 | -0.001 | -0.25 |