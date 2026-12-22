## T630 controls

### 1. F685 and F325 reproduction (required)

| Item | Lang | Logged | This run | Match |
|---|---|---:|---:|---|
| lag-1 same-opening O/E, all same-page pairs (T586 pairs) | A | 0.39 | 0.435 | NO |
| lag-2 same-glyph O/E, F325's screen rerun (paragraph shuffle) | A | 1.2 | 1.197 | yes |
| lag-2 same-glyph O/E, this script (page shuffle, inside paragraphs) | A | 1.2 | 1.158 | within .10 |
| adjacent same-page pairs | A | 1443 | 1022 | NO |
| lag-1 same-opening O/E, all same-page pairs (T586 pairs) | B | 0.58 | 0.539 | NO |
| lag-2 same-glyph O/E, F325's screen rerun (paragraph shuffle) | B | 1.21 | 1.210 | yes |
| lag-2 same-glyph O/E, this script (page shuffle, inside paragraphs) | B | 1.21 | 1.155 | within .10 |
| adjacent same-page pairs | B | 2384 | 1022 | NO |

### 2. Planted ABAB on 20% of pages (required; found = lag-2 O/E above the chain's 95th percentile)

| Lang | Found | Needed | Median lag-2 O/E | Median chain p95 |
|---|---:|---:|---:|---:|
| A | 20/20 | 18 | 1.554 | 1.300 |
| B | 17/20 | 18 | 1.441 | 1.373 |

### 3. No-alternation negatives (supplementary; false alarm = lag-2 O/E above the chain's 95th percentile)

| Lang | Dataset | False alarms | Allowed | Median lag-2 O/E | Median chain p95 |
|---|---|---:|---:|---:|---:|
| A | within-page shuffle of the real openings | 0/20 | 3 | 0.982 | 1.184 |
| A | generated from the fitted chain, refitted | 0/20 | 3 | 1.301 | 1.469 |
| B | within-page shuffle of the real openings | 0/20 | 3 | 0.974 | 1.145 |
| B | generated from the fitted chain, refitted | 0/20 | 3 | 1.148 | 1.307 |

### 4. Shuffle null against the exact expectation (2,000 draws; supplementary)

| Lang | Lag | Null mean pairs | Exact E | Relative difference |
|---|---|---:|---:|---:|
| A | 1 | 112.44 | 112.91 | -0.0041 |
| A | 2 | 94.21 | 94.16 | +0.0005 |
| A | 3 | 75.52 | 75.41 | +0.0014 |
| A | 4 | 58.79 | 58.85 | -0.0009 |
| A | all1 | 121.51 | 121.91 | -0.0033 |
| B | 1 | 154.96 | 154.86 | +0.0006 |
| B | 2 | 143.84 | 143.73 | +0.0008 |
| B | 3 | 132.90 | 132.75 | +0.0012 |
| B | 4 | 122.18 | 122.14 | +0.0003 |
| B | all1 | 159.62 | 159.51 | +0.0007 |

Control 1 False, control 2 False; supplementary 3 True, 4 True. **Required controls pass: False**
