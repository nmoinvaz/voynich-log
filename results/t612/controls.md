## T612 controls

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

### 2. Planted ABAB on 10% of pages (required; found = lag-2 O/E above the chain's 95th percentile)

| Lang | Found | Needed | Median lag-2 O/E | Median chain p95 |
|---|---:|---:|---:|---:|
| A | 20/20 | 18 | 1.334 | 1.224 |
| B | 12/20 | 18 | 1.250 | 1.236 |

### 3. No-alternation negatives (supplementary; false alarm = lag-2 O/E above the chain's 95th percentile)

| Lang | Dataset | False alarms | Allowed | Median lag-2 O/E | Median chain p95 |
|---|---|---:|---:|---:|---:|
| A | within-page shuffle of the real openings | 0/20 | 3 | 1.025 | 1.168 |
| A | generated from the fitted chain, refitted | 1/20 | 3 | 1.231 | 1.409 |
| B | within-page shuffle of the real openings | 0/20 | 3 | 1.013 | 1.127 |
| B | generated from the fitted chain, refitted | 0/20 | 3 | 0.977 | 1.133 |

### 4. Shuffle null against the exact expectation (2,000 draws; supplementary)

| Lang | Lag | Null mean pairs | Exact E | Relative difference |
|---|---|---:|---:|---:|
| A | 1 | 161.55 | 161.58 | -0.0001 |
| A | 2 | 134.38 | 134.15 | +0.0017 |
| A | 3 | 107.28 | 106.99 | +0.0027 |
| A | 4 | 82.31 | 82.34 | -0.0004 |
| A | all1 | 175.58 | 175.64 | -0.0004 |
| B | 1 | 288.94 | 288.03 | +0.0031 |
| B | 2 | 221.39 | 221.06 | +0.0015 |
| B | 3 | 162.73 | 162.34 | +0.0024 |
| B | 4 | 121.40 | 121.60 | -0.0017 |
| B | all1 | 344.56 | 343.81 | +0.0022 |

Control 1 True, control 2 False; supplementary 3 True, 4 True. **Required controls pass: False**
