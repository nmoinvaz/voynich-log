## T630 controls

### 1. F685 and F325 reproduction (required)

| Item | Lang | Logged | This run | Match |
|---|---|---:|---:|---|
| lag-1 same-opening O/E, all same-page pairs (T586 pairs) | A | 0.39 | 0.387 | yes |
| lag-2 same-glyph O/E, F325's screen rerun (paragraph shuffle) | A | 1.2 | 1.197 | yes |
| lag-2 same-glyph O/E, this script (page shuffle, inside paragraphs) | A | 1.2 | 1.178 | within .10 |
| adjacent same-page pairs | A | 1443 | 1443 | yes |
| lag-1 same-opening O/E, all same-page pairs (T586 pairs) | B | 0.58 | 0.579 | yes |
| lag-2 same-glyph O/E, F325's screen rerun (paragraph shuffle) | B | 1.21 | 1.210 | yes |
| lag-2 same-glyph O/E, this script (page shuffle, inside paragraphs) | B | 1.21 | 1.113 | within .10 |
| adjacent same-page pairs | B | 2384 | 2384 | yes |

### 2. Planted ABAB on 20% of pages (required; found = lag-2 O/E above the chain's 95th percentile)

| Lang | Found | Needed | Median lag-2 O/E | Median chain p95 |
|---|---:|---:|---:|---:|
| A | 20/20 | 18 | 1.571 | 1.337 |
| B | 18/20 | 18 | 1.485 | 1.350 |

### 3. No-alternation negatives (supplementary; false alarm = lag-2 O/E above the chain's 95th percentile)

| Lang | Dataset | False alarms | Allowed | Median lag-2 O/E | Median chain p95 |
|---|---|---:|---:|---:|---:|
| A | within-page shuffle of the real openings | 0/20 | 3 | 0.988 | 1.155 |
| A | generated from the fitted chain, refitted | 0/20 | 3 | 1.251 | 1.406 |
| B | within-page shuffle of the real openings | 0/20 | 3 | 1.000 | 1.135 |
| B | generated from the fitted chain, refitted | 0/20 | 3 | 1.038 | 1.152 |

### 4. Shuffle null against the exact expectation (2,000 draws; supplementary)

| Lang | Lag | Null mean pairs | Exact E | Relative difference |
|---|---|---:|---:|---:|
| A | 1 | 161.42 | 161.58 | -0.0010 |
| A | 2 | 134.12 | 134.15 | -0.0003 |
| A | 3 | 107.00 | 106.99 | +0.0000 |
| A | 4 | 82.30 | 82.34 | -0.0005 |
| A | all1 | 175.45 | 175.64 | -0.0011 |
| B | 1 | 288.00 | 288.03 | -0.0001 |
| B | 2 | 221.83 | 221.06 | +0.0035 |
| B | 3 | 161.87 | 162.34 | -0.0029 |
| B | 4 | 122.05 | 121.60 | +0.0037 |
| B | all1 | 343.64 | 343.81 | -0.0005 |

Control 1 True, control 2 True; supplementary 3 True, 4 True. **Required controls pass: True**
