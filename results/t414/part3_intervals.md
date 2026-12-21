# T414 part 3: quire bootstrap and leave-one-quire-out

Quires drawn with replacement within A or B (A+B items from all quires), 1,000 draws, nulls inside a draw with 20 shuffles. Leave-one-quire-out (LOQO): the statistic with each quire left out (17–18 quires per layout). Rule: `RULE.md`.

**Deviation, decided after the first word-level bootstrap (item 1, ZL A, 200 draws; kept as `boot/boot_item1_ZL_A.json`):** a quire drawn twice repeats its exact word pairs, which the shuffle nulls never repeat, so word-level MI excess inflates several-fold (T225 a0b0: estimate .079, bootstrap percentile .32–1.29). The bootstrap is unusable there. Word-level and descriptive items (1, 3, 5, 7) are judged by the delete-one-quire jackknife 95% interval from the LOQO runs (estimate ± 1.96 SE), with no bootstrap draws. Glyph-level items (2, 4, 6, 8, 10) are judged by the pre-declared basic bootstrap interval; the jackknife is shown beside it. Bias = bootstrap mean − estimate.

| Item | Statistic | Variant | Layout | Estimate | Judged 95% interval | Basic bootstrap 95% | Percentile 95% (bias) | Jackknife 95% | LOQO min–max | Rule under the interval | LOQO quires that flip the point rule |
|---|---|---|---|---:|---|---|---|---|---|---|---|
| 1 | T219 both off − first off (ratio units; bar .30) | ZL | A | 0.85 | [0.43, 1.27] (jackknife) | [1.61, 1.86] | [-0.16, 0.09] (-0.91) | [0.43, 1.27] | 0.45–0.71 | pass | — |
| 1 | T219 both off − first off (ratio units; bar .30) | ZL | B | 0.54 | [-0.41, 1.49] (jackknife) | — | — | [-0.41, 1.49] | 0.20–0.91 | FAIL | T |
| 1 | T219 both off − first off (ratio units; bar .30) | IT2a | A | 0.65 | [-0.10, 1.41] (jackknife) | — | — | [-0.10, 1.41] | 0.39–0.82 | FAIL | — |
| 1 | T219 both off − first off (ratio units; bar .30) | IT2a | B | 0.43 | [-0.57, 1.43] (jackknife) | — | — | [-0.57, 1.43] | 0.26–0.96 | FAIL | T |
| 1 | T225 core a1b1 excess (bits) | ZL | A | 0.141 | [0.050, 0.232] (jackknife) | [-0.553, 0.010] | [0.272, 0.835] (+0.401) | [0.050, 0.232] | 0.107–0.158 | pass | — |
| 1 | T225 core a1b1 excess (bits) | ZL | B | 0.239 | [0.176, 0.303] (jackknife) | — | — | [0.176, 0.303] | 0.209–0.249 | pass | — |
| 1 | T225 core a1b1 excess (bits) | IT2a | A | 0.117 | [0.068, 0.165] (jackknife) | — | — | [0.068, 0.165] | 0.099–0.128 | pass | — |
| 1 | T225 core a1b1 excess (bits) | IT2a | B | 0.240 | [0.144, 0.336] (jackknife) | — | — | [0.144, 0.336] | 0.194–0.250 | pass | — |
| 1 | T225 core a2b1 excess (bits) | ZL | A | 0.142 | [0.056, 0.229] (jackknife) | [-0.254, 0.075] | [0.210, 0.539] (+0.213) | [0.056, 0.229] | 0.112–0.158 | descriptive | — |
| 1 | T225 core a2b1 excess (bits) | ZL | B | 0.154 | [0.096, 0.213] (jackknife) | — | — | [0.096, 0.213] | 0.128–0.164 | descriptive | — |
| 1 | T225 core a2b1 excess (bits) | IT2a | A | 0.125 | [0.076, 0.174] (jackknife) | — | — | [0.076, 0.174] | 0.107–0.135 | descriptive | — |
| 1 | T225 core a2b1 excess (bits) | IT2a | B | 0.170 | [0.087, 0.253] (jackknife) | — | — | [0.087, 0.253] | 0.126–0.177 | descriptive | — |
| 1 | T225 core a1b0 excess (bits) | ZL | A | 0.118 | [0.054, 0.182] (jackknife) | [-0.857, -0.077] | [0.313, 1.093] (+0.557) | [0.054, 0.182] | 0.098–0.131 | descriptive | — |
| 1 | T225 core a1b0 excess (bits) | ZL | B | 0.235 | [0.131, 0.340] (jackknife) | — | — | [0.131, 0.340] | 0.180–0.246 | descriptive | — |
| 1 | T225 core a1b0 excess (bits) | IT2a | A | 0.115 | [0.063, 0.167] (jackknife) | — | — | [0.063, 0.167] | 0.085–0.116 | descriptive | — |
| 1 | T225 core a1b0 excess (bits) | IT2a | B | 0.233 | [0.089, 0.377] (jackknife) | — | — | [0.089, 0.377] | 0.156–0.245 | descriptive | — |
| 1 | T225 whole-word excess a0b0 (bits) | ZL | A | 0.079 | [0.059, 0.098] (jackknife) | [-1.136, -0.162] | [0.320, 1.293] (+0.712) | [0.059, 0.098] | 0.075–0.085 | descriptive | — |
| 1 | T225 whole-word excess a0b0 (bits) | ZL | B | 0.186 | [0.070, 0.301] (jackknife) | — | — | [0.070, 0.301] | 0.120–0.192 | descriptive | — |
| 1 | T225 whole-word excess a0b0 (bits) | IT2a | A | 0.069 | [0.050, 0.089] (jackknife) | — | — | [0.050, 0.089] | 0.055–0.065 | descriptive | — |
| 1 | T225 whole-word excess a0b0 (bits) | IT2a | B | 0.171 | [0.051, 0.292] (jackknife) | — | — | [0.051, 0.292] | 0.101–0.174 | descriptive | — |
| 2 | In-line junction excess (bits) | ZL | A | 0.099 | [0.078, 0.101] (basic) | [0.078, 0.101] | [0.097, 0.120] (+0.008) | [0.084, 0.114] | 0.093–0.102 | pass | — |
| 2 | In-line junction excess (bits) | ZL | B | 0.209 | [0.193, 0.234] (basic) | [0.193, 0.234] | [0.184, 0.225] (+0.003) | [0.190, 0.228] | 0.202–0.213 | pass | — |
| 2 | Same glyph across the space (O/E; avoidance if < 1) | ZL | A | 0.634 | [0.564, 0.689] (basic) | [0.564, 0.689] | [0.579, 0.704] (+0.008) | [0.544, 0.724] | 0.612–0.662 | pass | — |
| 2 | Same glyph across the space (O/E; avoidance if < 1) | ZL | B | 0.749 | [0.702, 0.824] (basic) | [0.702, 0.824] | [0.674, 0.796] (+0.002) | [0.663, 0.835] | 0.723–0.785 | pass | — |
| 3 | End -> first glyph given rest (bits excess) | ZL | A | 0.0144 | [0.0093, 0.0196] (jackknife) | — | — | [0.0093, 0.0196] | 0.0130–0.0159 | descriptive | — |
| 3 | End -> first glyph given rest (bits excess) | ZL | B | 0.0166 | [0.0133, 0.0199] (jackknife) | — | — | [0.0133, 0.0199] | 0.0155–0.0173 | descriptive | — |
| 3 | End -> first glyph given rest (bits excess) | IT2a | A | 0.0135 | [0.0075, 0.0195] (jackknife) | — | — | [0.0075, 0.0195] | 0.0119–0.0151 | descriptive | — |
| 3 | End -> first glyph given rest (bits excess) | IT2a | B | 0.0157 | [0.0120, 0.0193] (jackknife) | — | — | [0.0120, 0.0193] | 0.0142–0.0166 | descriptive | — |
| 3 | End -> rest given first glyph (bits excess) | ZL | A | 0.0157 | [-0.0009, 0.0322] (jackknife) | — | — | [-0.0009, 0.0322] | 0.0105–0.0196 | descriptive | — |
| 3 | End -> rest given first glyph (bits excess) | ZL | B | 0.0184 | [0.0042, 0.0325] (jackknife) | — | — | [0.0042, 0.0325] | 0.0132–0.0214 | descriptive | — |
| 3 | End -> rest given first glyph (bits excess) | IT2a | A | 0.0140 | [0.0059, 0.0221] (jackknife) | — | — | [0.0059, 0.0221] | 0.0099–0.0149 | descriptive | — |
| 3 | End -> rest given first glyph (bits excess) | IT2a | B | 0.0162 | [0.0030, 0.0295] (jackknife) | — | — | [0.0030, 0.0295] | 0.0113–0.0195 | descriptive | — |
| 5 | Opening -> words 3-5 (bits excess) | ZL | A | 0.0007 | [-0.0038, 0.0052] (jackknife) | — | — | [-0.0038, 0.0052] | -0.0007–0.0020 | descriptive | — |
| 5 | Opening -> words 3-5 (bits excess) | ZL | B | 0.0009 | [-0.0026, 0.0044] (jackknife) | — | — | [-0.0026, 0.0044] | 0.0000–0.0023 | descriptive | — |
| 5 | Opening -> words 3-5 (bits excess) | IT2a | A | -0.0002 | [-0.0051, 0.0047] (jackknife) | — | — | [-0.0051, 0.0047] | -0.0014–0.0009 | descriptive | — |
| 5 | Opening -> words 3-5 (bits excess) | IT2a | B | 0.0003 | [-0.0027, 0.0034] (jackknife) | — | — | [-0.0027, 0.0034] | -0.0008–0.0014 | descriptive | — |
| 6 | Echo peak: O/E(d = 0) − mean O/E(d = ±2) (bar .05) | ZL | AB | 0.053 | [0.028, 0.088] (basic) | [0.028, 0.088] | [0.018, 0.079] (-0.001) | [0.006, 0.100] | 0.036–0.065 | FAIL | H, M |
| 6 | Echo O/E at d = 0 | ZL | AB | 1.098 | [1.071, 1.153] (basic) | [1.071, 1.153] | [1.042, 1.124] (-0.004) | [1.048, 1.147] | 1.078–1.109 | pass | — |
| 7 | R end-start | ZL | A | 0.185 | [0.153, 0.216] (jackknife) | — | — | [0.153, 0.216] | 0.171–0.190 | pass (inside 0.060–0.365) | — |
| 7 | R end-start | ZL | B | 0.180 | [0.084, 0.276] (jackknife) | — | — | [0.084, 0.276] | 0.168–0.229 | pass (inside 0.050–0.283) | — |
| 7 | R end-start | IT2a | A | 0.174 | [0.140, 0.207] (jackknife) | — | — | [0.140, 0.207] | 0.159–0.178 | pass (inside 0.057–0.376) | — |
| 7 | R end-start | IT2a | B | 0.184 | [0.102, 0.267] (jackknife) | — | — | [0.102, 0.267] | 0.164–0.221 | pass (inside 0.050–0.284) | — |
| 7 | R end-end | ZL | A | 0.085 | [0.060, 0.110] (jackknife) | — | — | [0.060, 0.110] | 0.082–0.094 | pass (inside 0.055–0.343) | — |
| 7 | R end-end | ZL | B | 0.064 | [-0.001, 0.128] (jackknife) | — | — | [-0.001, 0.128] | 0.056–0.094 | FAIL (inside 0.047–0.261) | — |
| 7 | R end-end | IT2a | A | 0.087 | [0.064, 0.109] (jackknife) | — | — | [0.064, 0.109] | 0.078–0.090 | pass (inside 0.059–0.351) | — |
| 7 | R end-end | IT2a | B | 0.064 | [0.017, 0.111] (jackknife) | — | — | [0.017, 0.111] | 0.054–0.087 | FAIL (inside 0.049–0.263) | — |
| 7 | R start-start | ZL | A | 0.116 | [0.085, 0.146] (jackknife) | — | — | [0.085, 0.146] | 0.099–0.118 | pass (inside 0.070–0.505) | — |
| 7 | R start-start | ZL | B | 0.090 | [0.046, 0.134] (jackknife) | — | — | [0.046, 0.134] | 0.087–0.114 | FAIL (inside 0.056–0.412) | — |
| 7 | R start-start | IT2a | A | 0.104 | [0.076, 0.132] (jackknife) | — | — | [0.076, 0.132] | 0.093–0.107 | pass (inside 0.065–0.505) | — |
| 7 | R start-start | IT2a | B | 0.105 | [0.062, 0.148] (jackknife) | — | — | [0.062, 0.148] | 0.090–0.122 | pass (inside 0.057–0.409) | — |
| 8 | Line-final m, centered excess share (bar .02) | ZL | AB | 0.142 | [0.085, 0.196] (basic) | [0.085, 0.196] | [0.089, 0.200] (-0.001) | [0.071, 0.214] | 0.109–0.158 | pass | — |
| 8 | Line-final r, centered excess share | ZL | AB | -0.118 | [-0.164, -0.079] (basic) | [-0.164, -0.079] | [-0.158, -0.073] (+0.001) | [-0.175, -0.061] | -0.132–-0.094 | descriptive | — |
| 8 | m before a stem, centered excess share | ZL | AB | 0.015 | [0.001, 0.028] (basic) | [0.001, 0.028] | [0.002, 0.029] (-0.000) | [-0.004, 0.034] | 0.007–0.021 | descriptive | — |

## Item 1: T225 pick with each quire left out

| Variant | Layout | LOQO runs whose best cell has a ≥ 1 and b ≥ 1 | Best cells | Rule (all runs) |
|---|---|---:|---|---|
| ZL | A | 11 of 11 | a2b1 8, a1b1 3 | pass |
| ZL | B | 7 of 9 | a1b1 7, a1b0 2 | FAIL |
| IT2a | A | 11 of 11 | a2b1 11 | pass |
| IT2a | B | 8 of 9 | a1b1 8, a1b0 1 | FAIL |
