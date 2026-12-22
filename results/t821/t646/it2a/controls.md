## T630 controls

### 1. F685 and F325 reproduction (required)

| Item | Lang | Logged | This run | Match |
|---|---|---:|---:|---|
| lag-1 same-opening O/E, all same-page pairs (T586 pairs) | A | 0.39 | 0.379 | NO |
| lag-2 same-glyph O/E, F325's screen rerun (paragraph shuffle) | A | 1.2 | 1.237 | NO |
| lag-2 same-glyph O/E, this script (page shuffle, inside paragraphs) | A | 1.2 | 1.193 | within .10 |
| adjacent same-page pairs | A | 1443 | 1443 | yes |
| lag-1 same-opening O/E, all same-page pairs (T586 pairs) | B | 0.58 | 0.559 | NO |
| lag-2 same-glyph O/E, F325's screen rerun (paragraph shuffle) | B | 1.21 | 1.191 | NO |
| lag-2 same-glyph O/E, this script (page shuffle, inside paragraphs) | B | 1.21 | 1.106 | FLAG: differs by 0.10 |
| adjacent same-page pairs | B | 2384 | 2384 | yes |

### 2. Planted ABAB on 20% of pages (required; found = lag-2 O/E above the chain's 95th percentile)

| Lang | Found | Needed | Median lag-2 O/E | Median chain p95 |
|---|---:|---:|---:|---:|
| A | 20/20 | 18 | 1.573 | 1.338 |
| B | 18/20 | 18 | 1.476 | 1.346 |

### 3. No-alternation negatives (supplementary; false alarm = lag-2 O/E above the chain's 95th percentile)

| Lang | Dataset | False alarms | Allowed | Median lag-2 O/E | Median chain p95 |
|---|---|---:|---:|---:|---:|
| A | within-page shuffle of the real openings | 0/20 | 3 | 0.983 | 1.153 |
| A | generated from the fitted chain, refitted | 1/20 | 3 | 1.299 | 1.443 |
| B | within-page shuffle of the real openings | 0/20 | 3 | 0.987 | 1.136 |
| B | generated from the fitted chain, refitted | 1/20 | 3 | 1.074 | 1.169 |

### 4. Shuffle null against the exact expectation (2,000 draws; supplementary)

| Lang | Lag | Null mean pairs | Exact E | Relative difference |
|---|---|---:|---:|---:|
| A | 1 | 158.32 | 158.33 | -0.0001 |
| A | 2 | 130.74 | 130.74 | +0.0000 |
| A | 3 | 103.39 | 103.44 | -0.0004 |
| A | 4 | 78.99 | 79.00 | -0.0001 |
| A | all1 | 174.35 | 174.35 | -0.0001 |
| B | 1 | 285.40 | 285.72 | -0.0011 |
| B | 2 | 219.43 | 218.76 | +0.0030 |
| B | 3 | 160.24 | 160.75 | -0.0032 |
| B | 4 | 120.61 | 120.29 | +0.0026 |
| B | all1 | 342.91 | 343.23 | -0.0009 |

Control 1 False, control 2 True; supplementary 3 True, 4 True. **Required controls pass: False**
