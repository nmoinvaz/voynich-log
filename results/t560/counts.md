# T560 counts (no length computed)

Label loci (type starts with L): 1028; in rings (T517/T527 rings): 298; non-ring label loci: 730.
Rings: 32 (section, type): [('C', 'Ri'), ('C', 'Ro'), ('Z', 'Lz')].

Rules (arm = rule-sections; sections are $I values):

- R1: strict: one L type, any other locus breaks the run (T542 baseline)
- R2: other locus types ignored; a change of L type breaks the run
- R3: other locus types ignored; all L types on a page form one run
- R4: other locus types ignored; one run per (page, L type), other L types ignored
- R5: as R2, and the '@' paragraph marker starts a new run
- R6: as R3, and the '@' paragraph marker starts a new run

Section sets: ALL = every section; noP = all but pharmaceutical; or one section.

| Arm | Runs of 4+ | Labels | Unreadable | Pages | Longest run |
|---|---:|---:|---:|---:|---:|
| R1-ALL | 53 | 550 | 18 | 30 | 49 |
| R1-noP | 31 | 389 | 14 | 18 | 49 |
| R1-A | 7 | 106 | 3 | 5 | 29 |
| R1-B | 9 | 74 | 1 | 8 | 20 |
| R1-C | 14 | 160 | 7 | 4 | 24 |
| R1-H | 0 | 0 | 0 | 0 | 0 |
| R1-P | 22 | 161 | 4 | 12 | 18 |
| R1-T | 1 | 49 | 3 | 1 | 49 |
| R1-Z | 0 | 0 | 0 | 0 | 0 |
| R2-ALL | 47 | 618 | 29 | 34 | 136 |
| R2-noP | 25 | 452 | 22 | 21 | 136 |
| R2-A | 7 | 113 | 3 | 5 | 29 |
| R2-B | 11 | 86 | 1 | 9 | 20 |
| R2-C | 4 | 169 | 9 | 4 | 136 |
| R2-H | 1 | 26 | 6 | 1 | 26 |
| R2-P | 22 | 166 | 7 | 13 | 18 |
| R2-T | 2 | 58 | 3 | 2 | 49 |
| R2-Z | 0 | 0 | 0 | 0 | 0 |
| R3-ALL | 37 | 719 | 32 | 37 | 136 |
| R3-noP | 22 | 485 | 23 | 22 | 136 |
| R3-A | 5 | 116 | 3 | 5 | 39 |
| R3-B | 10 | 115 | 2 | 10 | 33 |
| R3-C | 4 | 169 | 9 | 4 | 136 |
| R3-H | 1 | 26 | 6 | 1 | 26 |
| R3-P | 15 | 234 | 9 | 15 | 34 |
| R3-T | 2 | 59 | 3 | 2 | 50 |
| R3-Z | 0 | 0 | 0 | 0 | 0 |
| R4-ALL | 42 | 678 | 30 | 35 | 136 |
| R4-noP | 25 | 469 | 22 | 21 | 136 |
| R4-A | 6 | 115 | 3 | 5 | 29 |
| R4-B | 12 | 101 | 1 | 9 | 20 |
| R4-C | 4 | 169 | 9 | 4 | 136 |
| R4-H | 1 | 26 | 6 | 1 | 26 |
| R4-P | 17 | 209 | 8 | 14 | 30 |
| R4-T | 2 | 58 | 3 | 2 | 49 |
| R4-Z | 0 | 0 | 0 | 0 | 0 |
| R5-ALL | 16 | 199 | 11 | 12 | 34 |
| R5-noP | 16 | 199 | 11 | 12 | 34 |
| R5-A | 5 | 55 | 1 | 3 | 19 |
| R5-B | 5 | 36 | 0 | 4 | 10 |
| R5-C | 2 | 24 | 1 | 2 | 16 |
| R5-H | 1 | 26 | 6 | 1 | 26 |
| R5-P | 0 | 0 | 0 | 0 | 0 |
| R5-T | 3 | 58 | 3 | 2 | 34 |
| R5-Z | 0 | 0 | 0 | 0 | 0 |
| R6-ALL | 17 | 206 | 11 | 13 | 34 |
| R6-noP | 17 | 206 | 11 | 13 | 34 |
| R6-A | 5 | 55 | 1 | 3 | 19 |
| R6-B | 6 | 43 | 0 | 5 | 10 |
| R6-C | 2 | 24 | 1 | 2 | 16 |
| R6-H | 1 | 26 | 6 | 1 | 26 |
| R6-P | 0 | 0 | 0 | 0 | 0 |
| R6-T | 3 | 58 | 3 | 2 | 34 |
| R6-Z | 0 | 0 | 0 | 0 | 0 |

Code check against T542's arm (R1, section P): 22 runs, 161 labels; T542 reported 22 runs, 161 labels: pass.
Code check, fast scorer vs t542.stat on that arm (real labels; value not interpreted): agree to 1e-9: pass.
Code check, null sd (pure python 0.0878 vs numpy 0.0865, 4000 draws): pass.

Arms with >= 150 labels (power-tested): 20 of 54: R1-ALL, R1-noP, R1-C, R1-P, R2-ALL, R2-noP, R2-C, R2-P, R3-ALL, R3-noP, R3-C, R3-P, R4-ALL, R4-noP, R4-C, R4-P, R5-ALL, R5-noP, R6-ALL, R6-noP
