# T414 part 3: quire bootstrap and leave-one-quire-out

Quires drawn with replacement within A or B (A+B items from all quires), 1,000 draws, nulls inside a draw with 20 shuffles. Leave-one-quire-out (LOQO): the statistic with each quire left out (17–18 quires per layout). Rule: `RULE.md`.

**Deviation, decided after the first word-level bootstrap (item 1, ZL A, 200 draws; kept as `boot/boot_item1_ZL_A.json`):** a quire drawn twice repeats its exact word pairs, which the shuffle nulls never repeat, so word-level MI excess inflates several-fold (T225 a0b0: estimate .079, bootstrap percentile .32–1.29). The bootstrap is unusable there. Word-level and descriptive items (1, 3, 5, 7) are judged by the delete-one-quire jackknife 95% interval from the LOQO runs (estimate ± 1.96 SE), with no bootstrap draws. Glyph-level items (2, 4, 6, 8, 10) are judged by the pre-declared basic bootstrap interval; the jackknife is shown beside it. Bias = bootstrap mean − estimate.

| Item | Statistic | Variant | Layout | Estimate | Judged 95% interval | Basic bootstrap 95% | Percentile 95% (bias) | Jackknife 95% | LOQO min–max | Rule under the interval | LOQO quires that flip the point rule |
|---|---|---|---|---:|---|---|---|---|---|---|---|
| 1 | T219 both off − first off (ratio units; bar .30) | ZL | A | 0.85 | [0.43, 1.27] (jackknife) | [1.61, 1.86] | [-0.16, 0.09] (-0.91) | [0.43, 1.27] | 0.45–0.71 | pass | — |
| 1 | T225 core a1b1 excess (bits) | ZL | A | 0.141 | [0.050, 0.232] (jackknife) | [-0.553, 0.010] | [0.272, 0.835] (+0.401) | [0.050, 0.232] | 0.107–0.158 | pass | — |
| 1 | T225 core a2b1 excess (bits) | ZL | A | 0.142 | [0.056, 0.229] (jackknife) | [-0.254, 0.075] | [0.210, 0.539] (+0.213) | [0.056, 0.229] | 0.112–0.158 | descriptive | — |
| 1 | T225 core a1b0 excess (bits) | ZL | A | 0.118 | [0.054, 0.182] (jackknife) | [-0.857, -0.077] | [0.313, 1.093] (+0.557) | [0.054, 0.182] | 0.098–0.131 | descriptive | — |
| 1 | T225 whole-word excess a0b0 (bits) | ZL | A | 0.079 | [0.059, 0.098] (jackknife) | [-1.136, -0.162] | [0.320, 1.293] (+0.712) | [0.059, 0.098] | 0.075–0.085 | descriptive | — |

## Item 1: T225 pick with each quire left out

| Variant | Layout | LOQO runs whose best cell has a ≥ 1 and b ≥ 1 | Best cells | Rule (all runs) |
|---|---|---:|---|---|
| ZL | A | 11 of 11 | a2b1 8, a1b1 3 | pass |
