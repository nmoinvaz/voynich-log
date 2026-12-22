# T414 part 3: quire bootstrap and leave-one-quire-out

Quires drawn with replacement within A or B (A+B items from all quires); nulls inside a draw with 20 shuffles. Draws: 1,000 for item 6, 200 for items 2, 4, 8, 9 and 10 (machine load ~100), none for items 1, 3, 5 and 7 (see below). Leave-one-quire-out (LOQO): the statistic with each quire left out (A 11 quires, B 9, A+B 18). Rule: `RULE.md`.

**Deviation, decided after the first word-level bootstrap (item 1, ZL A, 200 draws; kept as `boot/boot_item1_ZL_A.json`):** a quire drawn twice repeats its exact word pairs, which the shuffle nulls never repeat, so word-level MI excess inflates several-fold (T225 a0b0: estimate .079, bootstrap percentile .32–1.29). The bootstrap is unusable there. Word-level and descriptive items (1, 3, 5, 7; and 9, whose strata are word frames, run later at 200 draws and showing the same inflation) are judged by the delete-one-quire jackknife 95% interval from the LOQO runs (estimate ± 1.96 SE), with no bootstrap draws. Glyph-level items (2, 4, 6, 8, 10) are judged by the pre-declared basic bootstrap interval; the jackknife is shown beside it. Bias = bootstrap mean − estimate. T219 draws its own random 4,000-pair subsamples (SD about .05 between seeds, `t219_seeds.md`), which the jackknife amplifies (g − 1)-fold, so its jackknife rows are too wide; read its LOQO column and the seed check instead.

| Item | Statistic | Variant | Layout | Estimate | Judged 95% interval | Basic bootstrap 95% | Percentile 95% (bias) | Jackknife 95% | LOQO min–max | Rule under the interval | LOQO quires that flip the point rule |
|---|---|---|---|---:|---|---|---|---|---|---|---|
| 1 | T219 both off − first off (ratio units; bar .30) | ZL | A | 0.85 | [0.43, 1.27] (jackknife) | [1.65, 1.86] | [-0.16, 0.05] (-0.90) | [0.43, 1.27] | 0.45–0.71 | pass | — |
| 1 | T219 both off − first off (ratio units; bar .30) | ZL | B | 0.54 | [-0.41, 1.49] (jackknife) | [0.66, 1.14] | [-0.05, 0.42] (-0.42) | [-0.41, 1.49] | 0.20–0.91 | FAIL | T |
| 1 | T219 both off − first off (ratio units; bar .30) | IT2a | A | 0.65 | [-0.10, 1.41] (jackknife) | — | — | [-0.10, 1.41] | 0.39–0.82 | FAIL | — |
| 1 | T219 both off − first off (ratio units; bar .30) | IT2a | B | 0.43 | [-0.57, 1.43] (jackknife) | — | — | [-0.57, 1.43] | 0.26–0.96 | FAIL | T |
| 1 | T225 core a1b1 excess (bits) | ZL | A | 0.141 | [0.050, 0.232] (jackknife) | [-0.615, -0.068] | [0.350, 0.897] (+0.380) | [0.050, 0.232] | 0.107–0.158 | pass | — |
| 1 | T225 core a1b1 excess (bits) | ZL | B | 0.239 | [0.176, 0.303] (jackknife) | [-0.575, 0.159] | [0.320, 1.054] (+0.416) | [0.176, 0.303] | 0.209–0.249 | pass | — |
| 1 | T225 core a1b1 excess (bits) | IT2a | A | 0.117 | [0.068, 0.165] (jackknife) | — | — | [0.068, 0.165] | 0.099–0.128 | pass | — |
| 1 | T225 core a1b1 excess (bits) | IT2a | B | 0.240 | [0.144, 0.336] (jackknife) | — | — | [0.144, 0.336] | 0.194–0.250 | pass | — |
| 1 | T225 core a2b1 excess (bits) | ZL | A | 0.142 | [0.056, 0.229] (jackknife) | [-0.300, 0.051] | [0.234, 0.585] (+0.202) | [0.056, 0.229] | 0.112–0.158 | descriptive | — |
| 1 | T225 core a2b1 excess (bits) | ZL | B | 0.154 | [0.096, 0.213] (jackknife) | [-0.282, 0.114] | [0.195, 0.591] (+0.221) | [0.096, 0.213] | 0.128–0.164 | descriptive | — |
| 1 | T225 core a2b1 excess (bits) | IT2a | A | 0.125 | [0.076, 0.174] (jackknife) | — | — | [0.076, 0.174] | 0.107–0.135 | descriptive | — |
| 1 | T225 core a2b1 excess (bits) | IT2a | B | 0.170 | [0.087, 0.253] (jackknife) | — | — | [0.087, 0.253] | 0.126–0.177 | descriptive | — |
| 1 | T225 core a1b0 excess (bits) | ZL | A | 0.118 | [0.054, 0.182] (jackknife) | [-0.918, -0.170] | [0.406, 1.154] (+0.526) | [0.054, 0.182] | 0.098–0.131 | descriptive | — |
| 1 | T225 core a1b0 excess (bits) | ZL | B | 0.235 | [0.131, 0.340] (jackknife) | [-0.719, 0.139] | [0.332, 1.189] (+0.507) | [0.131, 0.340] | 0.180–0.246 | descriptive | — |
| 1 | T225 core a1b0 excess (bits) | IT2a | A | 0.115 | [0.063, 0.167] (jackknife) | — | — | [0.063, 0.167] | 0.085–0.116 | descriptive | — |
| 1 | T225 core a1b0 excess (bits) | IT2a | B | 0.233 | [0.089, 0.377] (jackknife) | — | — | [0.089, 0.377] | 0.156–0.245 | descriptive | — |
| 1 | T225 whole-word excess a0b0 (bits) | ZL | A | 0.079 | [0.059, 0.098] (jackknife) | [-1.292, -0.294] | [0.452, 1.449] (+0.666) | [0.059, 0.098] | 0.075–0.085 | descriptive | — |
| 1 | T225 whole-word excess a0b0 (bits) | ZL | B | 0.186 | [0.070, 0.301] (jackknife) | [-0.944, 0.068] | [0.304, 1.316] (+0.625) | [0.070, 0.301] | 0.120–0.192 | descriptive | — |
| 1 | T225 whole-word excess a0b0 (bits) | IT2a | A | 0.069 | [0.050, 0.089] (jackknife) | — | — | [0.050, 0.089] | 0.055–0.065 | descriptive | — |
| 1 | T225 whole-word excess a0b0 (bits) | IT2a | B | 0.171 | [0.051, 0.292] (jackknife) | — | — | [0.051, 0.292] | 0.101–0.174 | descriptive | — |
| 2 | In-line junction excess (bits) | ZL | A | 0.099 | [0.078, 0.101] (basic) | [0.078, 0.101] | [0.097, 0.120] (+0.008) | [0.084, 0.114] | 0.093–0.102 | pass | — |
| 2 | In-line junction excess (bits) | ZL | B | 0.209 | [0.193, 0.234] (basic) | [0.193, 0.234] | [0.184, 0.225] (+0.003) | [0.190, 0.228] | 0.202–0.213 | pass | — |
| 2 | In-line junction excess (bits) | IT2a | A | 0.079 | [0.044, 0.085] (basic) | [0.044, 0.085] | [0.073, 0.114] (+0.009) | [0.064, 0.094] | 0.076–0.083 | pass | — |
| 2 | In-line junction excess (bits) | IT2a | B | 0.195 | [0.175, 0.223] (basic) | [0.175, 0.223] | [0.166, 0.214] (+0.002) | [0.173, 0.216] | 0.186–0.199 | pass | — |
| 2 | Same glyph across the space (O/E; avoidance if < 1) | ZL | A | 0.634 | [0.564, 0.689] (basic) | [0.564, 0.689] | [0.579, 0.704] (+0.008) | [0.544, 0.724] | 0.612–0.662 | pass | — |
| 2 | Same glyph across the space (O/E; avoidance if < 1) | ZL | B | 0.749 | [0.702, 0.824] (basic) | [0.702, 0.824] | [0.674, 0.796] (+0.002) | [0.663, 0.835] | 0.723–0.785 | pass | — |
| 2 | Same glyph across the space (O/E; avoidance if < 1) | IT2a | A | 0.689 | [0.615, 0.761] (basic) | [0.615, 0.761] | [0.617, 0.763] (-0.001) | [0.618, 0.760] | 0.676–0.713 | pass | — |
| 2 | Same glyph across the space (O/E; avoidance if < 1) | IT2a | B | 0.864 | [0.821, 0.968] (basic) | [0.821, 0.968] | [0.759, 0.906] (-0.016) | [0.723, 1.004] | 0.793–0.889 | pass | — |
| 3 | End -> first glyph given rest (bits excess) | ZL | A | 0.0144 | [0.0093, 0.0196] (jackknife) | — | — | [0.0093, 0.0196] | 0.0130–0.0159 | descriptive | — |
| 3 | End -> first glyph given rest (bits excess) | ZL | B | 0.0166 | [0.0133, 0.0199] (jackknife) | — | — | [0.0133, 0.0199] | 0.0155–0.0173 | descriptive | — |
| 3 | End -> first glyph given rest (bits excess) | IT2a | A | 0.0135 | [0.0075, 0.0195] (jackknife) | — | — | [0.0075, 0.0195] | 0.0119–0.0151 | descriptive | — |
| 3 | End -> first glyph given rest (bits excess) | IT2a | B | 0.0157 | [0.0120, 0.0193] (jackknife) | — | — | [0.0120, 0.0193] | 0.0142–0.0166 | descriptive | — |
| 3 | End -> rest given first glyph (bits excess) | ZL | A | 0.0157 | [-0.0009, 0.0322] (jackknife) | — | — | [-0.0009, 0.0322] | 0.0105–0.0196 | descriptive | — |
| 3 | End -> rest given first glyph (bits excess) | ZL | B | 0.0184 | [0.0042, 0.0325] (jackknife) | — | — | [0.0042, 0.0325] | 0.0132–0.0214 | descriptive | — |
| 3 | End -> rest given first glyph (bits excess) | IT2a | A | 0.0140 | [0.0059, 0.0221] (jackknife) | — | — | [0.0059, 0.0221] | 0.0099–0.0149 | descriptive | — |
| 3 | End -> rest given first glyph (bits excess) | IT2a | B | 0.0162 | [0.0030, 0.0295] (jackknife) | — | — | [0.0030, 0.0295] | 0.0113–0.0195 | descriptive | — |
| 4 | Junction across line breaks (bits excess) | ZL | A | -0.011 | [-0.094, -0.017] (basic) | [-0.094, -0.017] | [-0.005, 0.072] (+0.038) | [-0.043, 0.021] | -0.020–-0.003 | descriptive | — |
| 4 | Junction across line breaks (bits excess) | ZL | B | -0.004 | [-0.108, -0.006] (basic) | [-0.108, -0.006] | [-0.002, 0.099] (+0.031) | [-0.020, 0.012] | -0.010–-0.000 | descriptive | — |
| 4 | Junction across line breaks (bits excess) | IT2a | A | -0.009 | [-0.068, -0.011] (basic) | [-0.068, -0.011] | [-0.006, 0.051] (+0.031) | [-0.032, 0.015] | -0.015–-0.003 | descriptive | — |
| 4 | Junction across line breaks (bits excess) | IT2a | B | 0.002 | [-0.103, -0.002] (basic) | [-0.103, -0.002] | [0.005, 0.106] (+0.029) | [-0.009, 0.012] | -0.001–0.006 | descriptive | — |
| 4 | In-line junction at the break sample size (bits excess) | ZL | A | 0.114 | [0.040, 0.121] (basic) | [0.040, 0.121] | [0.107, 0.189] (+0.031) | [-0.021, 0.250] | 0.082–0.162 | descriptive | — |
| 4 | In-line junction at the break sample size (bits excess) | ZL | B | 0.262 | [0.233, 0.335] (basic) | [0.233, 0.335] | [0.188, 0.291] (-0.018) | [0.168, 0.356] | 0.205–0.265 | descriptive | — |
| 4 | In-line junction at the break sample size (bits excess) | IT2a | A | 0.104 | [0.054, 0.113] (basic) | [0.054, 0.113] | [0.096, 0.154] (+0.021) | [0.018, 0.191] | 0.094–0.150 | descriptive | — |
| 4 | In-line junction at the break sample size (bits excess) | IT2a | B | 0.267 | [0.239, 0.409] (basic) | [0.239, 0.409] | [0.126, 0.295] (-0.040) | [0.153, 0.382] | 0.197–0.257 | descriptive | — |
| 4 | Break / in-line excess | ZL | A | -0.10 | [-0.70, -0.17] (basic) | [-0.70, -0.17] | [-0.03, 0.50] (+0.28) | [-0.43, 0.24] | -0.18–-0.03 | descriptive | — |
| 4 | Break / in-line excess | ZL | B | -0.02 | [-0.47, -0.02] (basic) | [-0.47, -0.02] | [-0.01, 0.43] (+0.13) | [-0.09, 0.06] | -0.05–-0.00 | descriptive | — |
| 4 | Break / in-line excess | IT2a | A | -0.08 | [-0.60, -0.10] (basic) | [-0.60, -0.10] | [-0.06, 0.44] (+0.27) | [-0.29, 0.13] | -0.14–-0.02 | descriptive | — |
| 4 | Break / in-line excess | IT2a | B | 0.01 | [-0.54, -0.01] (basic) | [-0.54, -0.01] | [0.02, 0.55] (+0.13) | [-0.04, 0.05] | -0.01–0.02 | descriptive | — |
| 4 | Same opening glyph as the line above (O/E; avoidance if < 1) | ZL | A | 0.412 | [0.294, 0.523] (basic) | [0.294, 0.523] | [0.301, 0.530] (+0.002) | [0.252, 0.572] | 0.372–0.477 | pass | — |
| 4 | Same opening glyph as the line above (O/E; avoidance if < 1) | ZL | B | 0.641 | [0.499, 0.749] (basic) | [0.499, 0.749] | [0.533, 0.783] (+0.013) | [0.405, 0.877] | 0.574–0.750 | pass | — |
| 4 | Same opening glyph as the line above (O/E; avoidance if < 1) | IT2a | A | 0.397 | [0.229, 0.478] (basic) | [0.229, 0.478] | [0.316, 0.564] (+0.008) | [0.245, 0.548] | 0.351–0.448 | pass | — |
| 4 | Same opening glyph as the line above (O/E; avoidance if < 1) | IT2a | B | 0.621 | [0.512, 0.711] (basic) | [0.512, 0.711] | [0.532, 0.731] (+0.007) | [0.414, 0.829] | 0.551–0.707 | pass | — |
| 5 | Opening -> words 3-5 (bits excess) | ZL | A | 0.0007 | [-0.0038, 0.0052] (jackknife) | — | — | [-0.0038, 0.0052] | -0.0007–0.0020 | descriptive | — |
| 5 | Opening -> words 3-5 (bits excess) | ZL | B | 0.0009 | [-0.0026, 0.0044] (jackknife) | — | — | [-0.0026, 0.0044] | 0.0000–0.0023 | descriptive | — |
| 5 | Opening -> words 3-5 (bits excess) | IT2a | A | -0.0002 | [-0.0051, 0.0047] (jackknife) | — | — | [-0.0051, 0.0047] | -0.0014–0.0009 | descriptive | — |
| 5 | Opening -> words 3-5 (bits excess) | IT2a | B | 0.0003 | [-0.0027, 0.0034] (jackknife) | — | — | [-0.0027, 0.0034] | -0.0008–0.0014 | descriptive | — |
| 6 | Echo peak: O/E(d = 0) − mean O/E(d = ±2) (bar .05) | ZL | AB | 0.053 | [0.030, 0.087] (basic) | [0.030, 0.087] | [0.019, 0.077] (-0.003) | [0.006, 0.100] | 0.036–0.065 | FAIL | H, M |
| 6 | Echo peak: O/E(d = 0) − mean O/E(d = ±2) (bar .05) | IT2a | AB | 0.053 | [0.027, 0.082] (basic) | [0.027, 0.082] | [0.025, 0.079] (-0.003) | [0.009, 0.098] | 0.043–0.065 | FAIL | C, M, O, Q, S |
| 6 | Echo O/E at d = 0 | ZL | AB | 1.098 | [1.071, 1.126] (basic) | [1.071, 1.126] | [1.069, 1.124] (-0.001) | [1.048, 1.147] | 1.078–1.109 | pass | — |
| 6 | Echo O/E at d = 0 | IT2a | AB | 1.105 | [1.072, 1.140] (basic) | [1.072, 1.140] | [1.071, 1.139] (-0.006) | [1.059, 1.152] | 1.087–1.113 | pass | — |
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
| 8 | Line-final m, centered excess share (bar .02) | ZL | AB | 0.142 | [0.098, 0.186] (basic) | [0.098, 0.186] | [0.098, 0.187] (-0.008) | [0.071, 0.214] | 0.109–0.158 | pass | — |
| 8 | Line-final m, centered excess share (bar .02) | IT2a | AB | 0.152 | [0.085, 0.191] (basic) | [0.085, 0.191] | [0.113, 0.220] (+0.018) | [0.079, 0.225] | 0.119–0.168 | pass | — |
| 8 | Line-final r, centered excess share | ZL | AB | -0.118 | [-0.146, -0.088] (basic) | [-0.146, -0.088] | [-0.149, -0.091] (+0.005) | [-0.175, -0.061] | -0.132–-0.094 | descriptive | — |
| 8 | Line-final r, centered excess share | IT2a | AB | -0.123 | [-0.134, -0.079] (basic) | [-0.134, -0.079] | [-0.168, -0.112] (-0.015) | [-0.175, -0.072] | -0.133–-0.100 | descriptive | — |
| 8 | m before a stem, centered excess share | ZL | AB | 0.015 | [0.010, 0.029] (basic) | [0.010, 0.029] | [0.000, 0.020] (-0.004) | [-0.004, 0.034] | 0.007–0.021 | descriptive | — |
| 8 | m before a stem, centered excess share | IT2a | AB | 0.016 | [0.006, 0.028] (basic) | [0.006, 0.028] | [0.005, 0.027] (-0.001) | [0.000, 0.033] | 0.010–0.020 | descriptive | — |
| 9 | sh plume -> next first glyph, given the frame (bits excess) | ZL | AB | 0.0165 | [0.0082, 0.0248] (jackknife) | [-0.0260, 0.0118] | [0.0212, 0.0590] (+0.0197) | [0.0082, 0.0248] | 0.0146–0.0191 | descriptive | — |
| 9 | sh plume -> next first glyph, given the frame (bits excess) | IT2a | AB | 0.0161 | [0.0093, 0.0230] (jackknife) | [-0.0478, 0.0078] | [0.0245, 0.0801] (+0.0216) | [0.0093, 0.0230] | 0.0144–0.0179 | descriptive | — |
| 10 | End lock (T402) | ZL | A | 0.779 | [0.775, 0.792] (basic) | [0.775, 0.792] | [0.767, 0.784] (-0.004) | [0.766, 0.793] | 0.773–0.779 | descriptive | — |
| 10 | End lock (T402) | ZL | B | 0.808 | [0.789, 0.822] (basic) | [0.789, 0.822] | [0.793, 0.826] (+0.001) | [0.774, 0.841] | 0.793–0.816 | descriptive | — |
| 10 | End lock (T402) | IT2a | A | 0.773 | [0.762, 0.781] (basic) | [0.762, 0.781] | [0.765, 0.783] (+0.002) | [0.758, 0.788] | 0.769–0.778 | descriptive | — |
| 10 | End lock (T402) | IT2a | B | 0.805 | [0.784, 0.818] (basic) | [0.784, 0.818] | [0.791, 0.825] (+0.006) | [0.768, 0.842] | 0.795–0.822 | descriptive | — |

## Item 1: T225 pick with each quire left out

| Variant | Layout | LOQO runs whose best cell has a ≥ 1 and b ≥ 1 | Best cells | Rule (all runs) |
|---|---|---:|---|---|
| ZL | A | 11 of 11 | a2b1 8, a1b1 3 | pass |
| ZL | B | 7 of 9 | a1b1 7, a1b0 2 | FAIL |
| IT2a | A | 11 of 11 | a2b1 11 | pass |
| IT2a | B | 8 of 9 | a1b1 8, a1b0 1 | FAIL |
