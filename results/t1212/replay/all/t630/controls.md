## T630 controls

### 1. F685 and F325 reproduction (required)

| Item | Lang | Logged | This run | Match |
|---|---|---:|---:|---|
| lag-1 same-opening O/E, all same-page pairs (T586 pairs) | A | 0.39 | 0.394 | yes |
| lag-2 same-glyph O/E, F325's screen rerun (paragraph shuffle) | A | 1.2 | 1.197 | yes |
| lag-2 same-glyph O/E, this script (page shuffle, inside paragraphs) | A | 1.2 | 1.140 | within .10 |
| adjacent same-page pairs | A | 1443 | 1442 | NO |
| lag-1 same-opening O/E, all same-page pairs (T586 pairs) | B | 0.58 | 0.557 | NO |
| lag-2 same-glyph O/E, F325's screen rerun (paragraph shuffle) | B | 1.21 | 1.210 | yes |
| lag-2 same-glyph O/E, this script (page shuffle, inside paragraphs) | B | 1.21 | 1.096 | FLAG: differs by 0.11 |
| adjacent same-page pairs | B | 2384 | 2383 | NO |

### 2. Planted ABAB on 20% of pages (required; found = lag-2 O/E above the chain's 95th percentile)

| Lang | Found | Needed | Median lag-2 O/E | Median chain p95 |
|---|---:|---:|---:|---:|
| A | 20/20 | 18 | 1.593 | 1.326 |
| B | 20/20 | 18 | 1.502 | 1.366 |

### 3. No-alternation negatives (supplementary; false alarm = lag-2 O/E above the chain's 95th percentile)

| Lang | Dataset | False alarms | Allowed | Median lag-2 O/E | Median chain p95 |
|---|---|---:|---:|---:|---:|
| A | within-page shuffle of the real openings | 0/20 | 3 | 1.046 | 1.167 |
| A | generated from the fitted chain, refitted | 2/20 | 3 | 1.287 | 1.421 |
| B | within-page shuffle of the real openings | 1/20 | 3 | 1.016 | 1.133 |
| B | generated from the fitted chain, refitted | 2/20 | 3 | 1.066 | 1.176 |

### 4. Shuffle null against the exact expectation (2,000 draws; supplementary)

| Lang | Lag | Null mean pairs | Exact E | Relative difference |
|---|---|---:|---:|---:|
| A | 1 | 159.67 | 158.98 | +0.0043 |
| A | 2 | 132.18 | 132.41 | -0.0017 |
| A | 3 | 106.08 | 106.05 | +0.0002 |
| A | 4 | 82.11 | 82.20 | -0.0012 |
| A | all1 | 173.11 | 172.47 | +0.0038 |
| B | 1 | 277.47 | 277.62 | -0.0005 |
| B | 2 | 207.36 | 207.08 | +0.0014 |
| B | 3 | 146.58 | 146.83 | -0.0017 |
| B | 4 | 106.30 | 106.82 | -0.0049 |
| B | all1 | 337.43 | 337.52 | -0.0003 |

Control 1 False, control 2 True; supplementary 3 True, 4 True. **Required controls pass: False**
