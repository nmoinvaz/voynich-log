## T630 controls

### 1. F685 and F325 reproduction (required)

| Item | Lang | Logged | This run | Match |
|---|---|---:|---:|---|
| lag-1 same-opening O/E, all same-page pairs (T586 pairs) | A | 0.39 | 0.398 | NO |
| lag-2 same-glyph O/E, F325's screen rerun (paragraph shuffle) | A | 1.2 | 1.197 | yes |
| lag-2 same-glyph O/E, this script (page shuffle, inside paragraphs) | A | 1.2 | 1.194 | within .10 |
| adjacent same-page pairs | A | 1443 | 1397 | NO |
| lag-1 same-opening O/E, all same-page pairs (T586 pairs) | B | 0.58 | 0.574 | NO |
| lag-2 same-glyph O/E, F325's screen rerun (paragraph shuffle) | B | 1.21 | 1.210 | yes |
| lag-2 same-glyph O/E, this script (page shuffle, inside paragraphs) | B | 1.21 | 1.091 | FLAG: differs by 0.12 |
| adjacent same-page pairs | B | 2384 | 2328 | NO |

### 2. Planted ABAB on 20% of pages (required; found = lag-2 O/E above the chain's 95th percentile)

| Lang | Found | Needed | Median lag-2 O/E | Median chain p95 |
|---|---:|---:|---:|---:|
| A | 20/20 | 18 | 1.573 | 1.296 |
| B | 19/20 | 18 | 1.485 | 1.376 |

### 3. No-alternation negatives (supplementary; false alarm = lag-2 O/E above the chain's 95th percentile)

| Lang | Dataset | False alarms | Allowed | Median lag-2 O/E | Median chain p95 |
|---|---|---:|---:|---:|---:|
| A | within-page shuffle of the real openings | 0/20 | 3 | 1.044 | 1.168 |
| A | generated from the fitted chain, refitted | 1/20 | 3 | 1.284 | 1.443 |
| B | within-page shuffle of the real openings | 0/20 | 3 | 1.001 | 1.134 |
| B | generated from the fitted chain, refitted | 0/20 | 3 | 1.044 | 1.155 |

### 4. Shuffle null against the exact expectation (2,000 draws; supplementary)

| Lang | Lag | Null mean pairs | Exact E | Relative difference |
|---|---|---:|---:|---:|
| A | 1 | 153.02 | 153.25 | -0.0016 |
| A | 2 | 126.40 | 126.43 | -0.0002 |
| A | 3 | 100.21 | 99.97 | +0.0024 |
| A | 4 | 76.28 | 76.41 | -0.0017 |
| A | all1 | 168.03 | 168.19 | -0.0009 |
| B | 1 | 275.45 | 275.37 | +0.0003 |
| B | 2 | 211.07 | 210.84 | +0.0011 |
| B | 3 | 155.28 | 155.18 | +0.0007 |
| B | 4 | 116.83 | 116.71 | +0.0010 |
| B | all1 | 331.09 | 330.89 | +0.0006 |

Control 1 False, control 2 True; supplementary 3 True, 4 True. **Required controls pass: False**
