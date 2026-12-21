## T384a: line ends on the fold side (voynich_20261028/data/ZL3b-n.txt)

Single-panel leaves, paragraph lines except each paragraph's last, 2+ words. D = verso minus recto, centered within (leaf, words per line 2-5 / 6-8 / 9+); null permutes side within strata (100 draws; controls 1000).

### Controls: Latin Bible poured into the same lines (M1 = last word ends in m)

| Pour offset | Plain D | z | Planted D | z |
|---|---:|---:|---:|---:|
| 0 | +0.038 | 2.97 | +0.075 | 5.61 |
| 90000 | +0.033 | 2.66 | +0.061 | 4.46 |
| 180000 | -0.002 | -0.12 | +0.037 | 2.58 |
| 270000 | -0.022 | -1.67 | +0.017 | 1.25 |
| 360000 | -0.013 | -0.96 | +0.018 | 1.23 |

- Positive control (planted z >= 1.96 in >= 4 of 5): 3/5. Negative (plain |z| >= 1.96 in <= 1 of 5): 2/5. Controls FAIL.

### Voynich

| Measure | Layout | Leaves | Lines v / r | Raw v / r | D | 95% interval | z |
|---|---|---:|---|---|---:|---|---:|
| M1 ends in m | AB | 86 | 1351 / 1400 | 0.166 / 0.156 | +0.012 | -0.013 to +0.037 | 0.90 |
| M1 ends in m | A | 51 | 538 / 530 | 0.112 / 0.113 | +0.010 | -0.027 to +0.047 | 0.31 |
| M1 ends in m | B | 35 | 813 / 870 | 0.202 / 0.183 | +0.013 | -0.023 to +0.049 | 0.58 |
| M2 last-word shortening | AB | 86 | 1343 / 1397 | -0.316 / -0.244 | -0.049 | -0.189 to +0.092 | -0.76 |
| M2 last-word shortening | A | 51 | 536 / 530 | -0.138 / 0.097 | -0.166 | -0.354 to +0.022 | -1.63 |
| M2 last-word shortening | B | 35 | 807 / 867 | -0.434 / -0.453 | +0.026 | -0.124 to +0.176 | 0.38 |

Exploratory, last glyph by side (A+B, same strata):

| Last glyph | Raw v / r | D | z |
|---|---|---:|---:|
| `y` | 0.360 / 0.391 | -0.031 | -1.78 |
| `n` | 0.148 / 0.132 | +0.013 | 1.16 |
| `l` | 0.124 / 0.134 | -0.006 | -0.48 |
| `r` | 0.081 / 0.089 | -0.005 | -0.48 |
| `s` | 0.041 / 0.026 | +0.012 | 1.93 |
| `m` | 0.166 / 0.156 | +0.012 | 0.92 |
| `o` | 0.015 / 0.014 | +0.001 | 0.20 |

- Rule (posted on #28 before the run): supported if ZL A+B M1 z >= 3 (versos higher) and IT2a z >= 2 same way; refuted if both transcriptions' M1 interval upper bound < +.04 and |z| < 2; control-failed if either control fails; else undecided.
- This transcription: control-failed
