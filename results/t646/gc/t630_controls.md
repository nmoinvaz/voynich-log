## T630 controls

### 1. F685 and F325 reproduction (required)

| Item | Lang | Logged | This run | Match |
|---|---|---:|---:|---|
| lag-1 same-opening O/E, all same-page pairs (T586 pairs) | A | 0.39 | 0.394 | yes |
| lag-2 same-glyph O/E, F325's screen rerun (paragraph shuffle) | A | 1.2 | 1.197 | yes |
| lag-2 same-glyph O/E, this script (page shuffle, inside paragraphs) | A | 1.2 | 1.139 | within .10 |
| adjacent same-page pairs | A | 1443 | 1442 | NO |
| lag-1 same-opening O/E, all same-page pairs (T586 pairs) | B | 0.58 | 0.565 | NO |
| lag-2 same-glyph O/E, F325's screen rerun (paragraph shuffle) | B | 1.21 | 1.210 | yes |
| lag-2 same-glyph O/E, this script (page shuffle, inside paragraphs) | B | 1.21 | 1.093 | FLAG: differs by 0.12 |
| adjacent same-page pairs | B | 2384 | 2383 | NO |

### 2. Planted ABAB on 20% of pages (required; found = lag-2 O/E above the chain's 95th percentile)

| Lang | Found | Needed | Median lag-2 O/E | Median chain p95 |
|---|---:|---:|---:|---:|
| A | 20/20 | 18 | 1.589 | 1.323 |
| B | 20/20 | 18 | 1.500 | 1.362 |

### 3. No-alternation negatives (supplementary; false alarm = lag-2 O/E above the chain's 95th percentile)

| Lang | Dataset | False alarms | Allowed | Median lag-2 O/E | Median chain p95 |
|---|---|---:|---:|---:|---:|
| A | within-page shuffle of the real openings | 0/20 | 3 | 1.041 | 1.164 |
| A | generated from the fitted chain, refitted | 2/20 | 3 | 1.281 | 1.421 |
| B | within-page shuffle of the real openings | 1/20 | 3 | 1.013 | 1.133 |
| B | generated from the fitted chain, refitted | 2/20 | 3 | 1.085 | 1.187 |

### 4. Shuffle null against the exact expectation (2,000 draws; supplementary)

| Lang | Lag | Null mean pairs | Exact E | Relative difference |
|---|---|---:|---:|---:|
| A | 1 | 159.92 | 159.24 | +0.0043 |
| A | 2 | 132.38 | 132.59 | -0.0016 |
| A | 3 | 106.17 | 106.16 | +0.0001 |
| A | 4 | 82.13 | 82.23 | -0.0011 |
| A | all1 | 173.41 | 172.77 | +0.0037 |
| B | 1 | 278.15 | 278.26 | -0.0004 |
| B | 2 | 208.04 | 207.73 | +0.0015 |
| B | 3 | 147.24 | 147.45 | -0.0014 |
| B | 4 | 106.86 | 107.38 | -0.0048 |
| B | all1 | 338.08 | 338.15 | -0.0002 |

Control 1 False, control 2 True; supplementary 3 True, 4 True. **Required controls pass: False**
