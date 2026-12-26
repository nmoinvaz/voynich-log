## T1833 controls

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.

### 1. The harness against T535, seed 610

| Lang | Lines | Layout | Equal, current code | Equal, old sum | Drift rho now | Committed | Misses | Letters read |
|---|---|---|---:|---:|---:|---:|---|---:|
| A | identical | identical | 15/16 | 16/16 | 0.175347 | 0.175287 | R, near, halves | 99.26% |
| B | identical | identical | 15/16 | 16/16 | 0.062269 | 0.062235 | wordmi, near, drift, types | 99.30% |

### 2. Cycle code with one group of all six tables and no head, seed 610

| Lang | Lines | Layout |
|---|---|---|
| A | identical | identical |
| B | identical | identical |

### 3. The T586 code here on the manuscript

| Lang and pair | O | O in T586 | E exact | E in T586 | Pass |
|---|---:|---:|---:|---:|---|
| A o>q | 79 | 79 | 39.15 | 39.06 | yes |
| A q>ch | 32 | 32 | 12.22 | 12.28 | yes |
| B q>ch | 32 | 32 | 9.28 | 9.32 | yes |
| B q>sh | 33 | 33 | 11.05 | 10.92 | yes |
| B d>q | 84 | 84 | 48.20 | 48.33 | yes |

| Lang | Gallows after gallows O/E | In T586 | Pass |
|---|---:|---:|---|
| A | 0.304 | 0.30 | yes |
| B | 0.553 | 0.55 | yes |

### 4. T535 seed 610 with line order shuffled within pages, 200 shuffles

| Lang | o>q O/E (E) | q>ch O/E (E) | q>sh O/E (E) | d>q O/E (E) | Mean absolute MI z |
|---|---:|---:|---:|---:|---:|
| A | 1.002 (66.8) | 1.005 (43.3) | 1.009 (35.8) | 0.977 (17.9) | 0.72 |
| B | 0.994 (105.9) | 1.000 (76.3) | 0.997 (62.3) | 1.001 (29.6) | 0.78 |

| Control | Pass |
|---|---|
| 1 | yes |
| 2 | yes |
| 3 | yes |
| 4 | yes |
