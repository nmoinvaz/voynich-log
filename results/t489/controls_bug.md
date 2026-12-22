## T489 controls

First run, kept: the script called the scribe with the chart name in place of `tab`, so f = 0 did not match. Nothing was scored.

Plaintext: Latin Bible, the first 56,000 letters (Genesis).

### 1. f = 0 against T466 (A) and T484 (B)

| Layout | Seed | Text byte-identical | Gate measures equal to 1e-9 |
|---|---:|---|---|
| A | 461 | False | False |
| B | 1 | False | False |
| B | 2 | False | False |
| B | 3 | False | False |
| B | 4 | False | False |
| B | 5 | False | False |

### 2. Plaintext letters recovered, seed 461

| f | A | B | A, no Latin | B, no Latin |
|---:|---:|---:|---:|---:|
| 0.00 | 99.86% | 99.73% | 93.44% | 92.89% |
| 0.03 | 99.82% | 99.68% | 93.14% | 92.69% |
| 0.06 | 99.70% | 99.68% | 93.19% | 92.21% |
| 0.09 | 99.76% | 99.56% | 92.60% | 92.25% |
| 0.12 | 99.62% | 99.41% | 92.45% | 91.79% |
| 0.18 | 99.43% | 99.33% | 92.32% | 91.23% |

Rates passing: [0, 0.03, 0.06, 0.09, 0.12, 0.18]

Controls pass: False
