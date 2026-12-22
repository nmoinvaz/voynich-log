## T490 controls

Plaintext: Latin Bible, the first 56,000 letters (Genesis on).

### 1. s = 0 against T484 (B) and T466 (A)

| Layout | Seed | Text byte-identical | Gate measures equal to 1e-9 |
|---|---:|---|---|
| B | 461 | (none saved) | True |
| B | 1 | True | - |
| B | 2 | True | - |
| B | 3 | True | - |
| B | 4 | True | - |
| B | 5 | True | - |
| A | 461 | True | - |

### 2. Decryption with the key, seed 461

| Order | s | Cards alpha beta1 beta2 beta3 gamma1 gamma2 | A | B |
|---|---:|---|---:|---:|
| fixed | 0 | 20 8 8 8 4 4 | 100.00% | 100.00% |
| fixed | 0.25 | 24 8 7 7 3 3 | 100.00% | 100.00% |
| fixed | 0.5 | 28 8 6 6 2 2 | 100.00% | 100.00% |
| fixed | 0.75 | 31 7 6 4 2 2 | 100.00% | 100.00% |
| fixed | 1 | 35 7 5 3 1 1 | 100.00% | 100.00% |
| fixed | 1.5 | 40 5 3 2 1 1 | 100.00% | 100.00% |
| fixed | 2 | 44 4 1 1 1 1 | 100.00% | 100.00% |
| fixed | 3 | 47 1 1 1 1 1 | 100.00% | 100.00% |
| rand1 | 0.25 | 24 8 7 6 4 3 | 100.00% | 100.00% |
| rand1 | 0.5 | 28 8 6 5 3 2 | 100.00% | 100.00% |
| rand1 | 0.75 | 32 7 4 4 3 2 | 100.00% | 100.00% |
| rand1 | 1 | 35 7 4 3 2 1 | 100.00% | 100.00% |
| rand1 | 1.5 | 41 6 2 1 1 1 | 100.00% | 100.00% |
| rand1 | 2 | 44 4 1 1 1 1 | 100.00% | 100.00% |
| rand1 | 3 | 47 1 1 1 1 1 | 100.00% | 100.00% |
| rand2 | 0.25 | 18 8 9 7 6 4 | 100.00% | 100.00% |
| rand2 | 0.5 | 15 8 11 7 7 4 | 100.00% | 100.00% |
| rand2 | 0.75 | 13 7 12 6 10 4 | 100.00% | 100.00% |
| rand2 | 1 | 11 6 13 5 13 4 | 100.00% | 100.00% |
| rand2 | 1.5 | 7 5 14 3 19 4 | 100.00% | 100.00% |
| rand2 | 2 | 4 3 13 2 27 3 | 100.00% | 100.00% |
| rand2 | 3 | 1 1 10 1 38 1 | 100.00% | 100.00% |
| rand3 | 0.25 | 19 7 9 10 4 3 | 100.00% | 100.00% |
| rand3 | 0.5 | 17 6 9 13 4 3 | 100.00% | 100.00% |
| rand3 | 0.75 | 15 5 10 16 4 2 | 100.00% | 100.00% |
| rand3 | 1 | 13 4 10 20 3 2 | 100.00% | 100.00% |
| rand3 | 1.5 | 9 2 10 27 3 1 | 100.00% | 100.00% |
| rand3 | 2 | 5 1 9 34 2 1 | 100.00% | 100.00% |
| rand3 | 3 | 1 1 5 43 1 1 | 100.00% | 100.00% |

Orders: fixed: alpha beta1 beta2 beta3 gamma1 gamma2; rand1: alpha beta1 gamma1 beta2 beta3 gamma2; rand2: gamma1 beta2 gamma2 beta1 beta3 alpha; rand3: beta3 beta2 gamma1 alpha beta1 gamma2

Controls pass: True
