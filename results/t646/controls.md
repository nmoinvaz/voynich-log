# T646 control: the published ZL values through the wrapper

| Job | Rows printed | Same as stored | Returned |
|---|---:|---:|---|
| t194 | 4 | 4 | yes |
| t219 | 14 | 14 | yes |
| t225 | 7 | 7 | yes |
| t330 | 16 | 16 | yes |
| t332 | 11 | 11 | yes |
| t358 | 16 | 16 | yes |
| t367 | 30 | 30 | yes |
| t369 | 30 | 30 | yes |
| t375 | 30 | 30 | yes |
| t377 | 13 | 13 | yes |
| t380 | 20 | 20 | yes |
| t383a | 25 | 25 | yes |
| t384b | 13 | 13 | yes |
| t386 | 16 | 16 | yes |
| t391 | 38 | 38 | yes |
| t395 | 27 | 27 | yes |
| t402 | 20 | 20 | yes |
| t403 | 14 | 14 | yes |
| t404 | 10 | 10 | yes |
| t407 | 10 | 10 | yes |
| t409 | 11 | 11 | yes |
| t412b | 39 | 39 | yes |
| t412c | 13 | 13 | yes |
| t412d | 69 | 69 | yes |
| t419b | 19 | 17 | see below |
| t419d | 41 | 41 | yes |
| t434a | 44 | 44 | yes |
| t434b | 51 | 51 | yes |
| t434g | 26 | 26 | yes |
| t434i | 21 | 21 | yes |
| t434k | 37 | 37 | yes |
| t434l | 29 | 29 | yes |
| t611 | 298 | 298 | yes |
| t630 | 30 | 30 | yes |
| t636 | 162 | 162 | yes |
| t643 | 22 | 22 | yes |
| t327 | 82 | 82 | yes |
| t327c | 410 | 410 | yes |

Rows that differ from the stored file:

- `t419b`: | A | -0.000 | 0.152 | 1.23 | 0.39 | 0.430 | 0.43 | pass |
- `t419b`: | B | 0.000 | 0.161 | 1.22 | 0.35 | 0.459 | 0.39 | pass |

T419b's two differing rows are its no-class plant, not the Voynich. `plant_none` walks a Python set of glyph tuples, so its draw
changes with the process's hash seed. Both runs pass that control. Every Voynich row of T419b is identical.

T326 ran through T414's replay: all 15 rows it computes equal `results/t326.md`. Item 3 equals T389's stored row to every digit.

## Each scored row on ZL, by the plan's bars

| Row | ZL value | ZL call |
|---|---|---|
| 1a | 2.96 vs 2.11 / 2.37 vs 1.83 | replicates |
| 1b | a2b1 / a1b1 | replicates |
| 1c | 0.071 / 0.112 | replicates |
| 1d | 0.138, 0.138 / 0.171, 0.088 | replicates |
| 1e | z 3.4, ratio 0.78 | replicates |
| 1f | 10 of 10 context-set | replicates |
| 1g | 4 of 4 free | replicates |
| 1h | 0.160 (Q3 0.59) / 0.218 (Q3 0.74) | replicates |
| 1i | -0.200 (z -27.7) / -0.191 (z -45.9) | replicates |
| 2a | 33.3 / 102.2 | replicates |
| 2b | 0.73 (z -6.8) / 0.80 (z -6.8) | replicates |
| 3a | 6.0 vs 3.0 / 11.8 vs 5.1 | replicates |
| 3b | 1.83 (1.11 to 4.72) / 1.01 (0.71 to 1.40) | replicates |
| 4a | z -1.2, in-line median 20.6 | replicates |
| 4b | z -0.59 | replicates |
| 4c | 0.48 (z -7.9) / 0.77 (z -5.3) | replicates |
| 4d | z -2.3 | replicates |
| 4e | z -0.1, excess -0.0002 | replicates |
| 4f | +0.024 (-0.025 to +0.070) | replicates |
| 5a | z 1.02 | replicates |
| 6a | peak +0.053, z 7.1, highest control +0.021 | replicates |
| 6b | -0.0058 (-0.0177 to +0.0053), midpoint +0.0587 | replicates |
| 7a | 0.18, 0.09, 0.11 / 0.18, 0.06, 0.09; word-like / word-like | replicates |
| 7b | 0.049 undecided / 0.048 copy-driven | replicates |
| 7c | letter (1.22 vs 3.53) / letter (1.51 vs 3.08) | replicates |
| 8a | +0.142, z 36.2 | replicates |
| 8b | +0.077, z 14.4; r +0.89, z 8.0 | replicates |
| 8c | +2.4%, p 0.0645 / -0.5%, p 0.3703 | replicates |
| 9a | z 7.4 | replicates |
| 9b | z 5.1 | replicates |
| 9c | z 6.1 | replicates |
| 9d | z 11.9, O/E 1.18 | replicates |
| 9e | z 0.0, O/E 0.94 | replicates |
| 10a | 0.777 / 0.807 vs 0.579 | replicates |
| 10b | 0.0080 / 0.0084 vs 0.0139 | replicates |
| 10c | 0.924 in 0.921-0.957 | replicates |
| 11a | -0.115 (-0.293 to +0.078), bar +0.261 | replicates |
| 11b | +0.218 (+0.178 to +0.262), M +0.073 | replicates |
| 11c | +0.046 (-0.029 to +0.129), bar +0.346 | replicates |
| 11d | +0.000 (-0.000 to +0.001), E_03 +0.016 | replicates |
| 11e | +0.000 (+0.000 to +0.000) of 398, bar 0.050 | replicates |
| 11f | +0.008 (-0.047 to +0.064), bar +0.091 | replicates |
| L1 | 33.5% / 37.2% | replicates |
| L5 | 1.178 vs 1.419 / 1.113 vs 1.135 | replicates |
| L2 | 0.559, p 0.0025 | replicates |
| L3 | 1.05 / 1.07 | replicates |
| L4 | 63 vs 37.1, 23 reverse, p 1.6e-07 | replicates |

ZL: 44 replicates
