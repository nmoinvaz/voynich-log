## T449 results

### Pliny

Chosen heavy point (A only): p=0.2, k=2; A misses 7; moved vs T448 heavy Pliny 3 (R, Rlast, oneedit), broken 2 (drift, edge).
Best moved count over the grid on A: 4.

| Quantity | A misses | B misses (per seed) |
|---|---:|---|
| Timm (T448) | 7 | 4 |
| T448 heavy Pliny (whole text) | 8 | 8 |
| Pliny heavy, p=0 | 9 | 7 |
| Pliny plain, p=0 | 9 | 9 |
| Pliny heavy + copy at chosen point (p=0.2, k=2) | 7 | 8 (8,8,9,8,7) |
| Pliny plain + copy at its own best A point (p=0.2, k=5) | 8 | 10 (10,10,8,9,10) |
| Pliny plain + copy at the heavy point | 9 | 10 (10,9,10,10,10) |

Copying alone does as well as abbreviation + copying on B: own point False, heavy point False.
Verdict (Pliny): undecided

Layout B trait detail, Pliny (value, matched seeds of 5):

| Trait | Voynich B | Timm | T448 heavy Pliny | Pliny heavy p=0 | Pliny heavy+copy | Pliny plain+copy (own) |
|---|---:|---:|---:|---:|---:|---:|
| Edge MI excess | +0.225 | +0.018 | +0.062 | +0.057 (0/1) | +0.031 (0/5) | +0.008 (0/5) |
| R (edge / within-word) | 0.14 | 0.01 | 0.09 | 0.08 (0/1) | 0.05 (0/5) | 0.01 (0/5) |
| Line reset (across / within) | 0.01 | 1.57 | 1.19 | 0.60 (0/1) | 0.41 (2/5) | 0.81 (1/5) |
| Word-pair MI excess | +0.082 | +0.056 | +0.047 | +0.097 (1/1) | +0.049 (0/5) | +0.048 (0/5) |
| Near-repeat excess | +29.4% | +22.5% | +7.3% | -0.9% (0/1) | +439.6% (0/5) | +437.7% (0/5) |
| Types with a one-edit neighbor | 99.7% | 97.3% | 77.3% | 73.6% (0/1) | 86.0% (5/5) | 80.7% (5/5) |
| Halves MI / entropy | +0.259 | +0.281 | +0.168 | +0.248 (1/1) | +0.177 (0/5) | +0.181 (0/5) |
| Vocabulary drift (rho, p) | +0.25, p 0.005 | +0.17, p 0.005 | +0.24, p 0.005 | +0.12 (1/1) | +0.12 (3/5) | +0.09 (2/5) |
| Types per 10k tokens | 2,307 | 2,121 | 4,844 | 3,829 (0/1) | 4,990 (0/5) | 5,042 (0/5) |
| End lock MF | 0.814 | 0.715 | 0.453 | 0.462 (0/1) | 0.451 (0/5) | 0.302 (0/5) |
| Word-length CV (signs) | 0.354 | 0.327 | 0.410 | 0.415 (1/1) | 0.419 (5/5) | 0.483 (0/5) |
| Last-sign share R_last | 0.615 | 0.514 | 0.623 | 0.696 (1/1) | 0.582 (5/5) | 0.665 (5/5) |

### Apicius

Chosen heavy point (A only): p=0.35, k=2; A misses 7; moved vs T448 heavy Pliny 2 (R, oneedit), broken 1 (edge).
Best moved count over the grid on A: 3.

| Quantity | A misses | B misses (per seed) |
|---|---:|---|
| Timm (T448) | 7 | 4 |
| T448 heavy Pliny (whole text) | 8 | 8 |
| Apicius heavy, p=0 | 8 | 8 |
| Apicius plain, p=0 | 8 | 9 |
| Apicius heavy + copy at chosen point (p=0.35, k=2) | 7 | 8 (8,8,8,7,8) |
| Apicius plain + copy at its own best A point (p=0.5, k=2) | 7 | 8 (8,8,8,7,8) |
| Apicius plain + copy at the heavy point | 8 | 9 (9,9,7,9,7) |

Copying alone does as well as abbreviation + copying on B: own point True, heavy point False.
Verdict (Apicius): undecided

Layout B trait detail, Apicius (value, matched seeds of 5):

| Trait | Voynich B | Timm | T448 heavy Pliny | Apicius heavy p=0 | Apicius heavy+copy | Apicius plain+copy (own) |
|---|---:|---:|---:|---:|---:|---:|
| Edge MI excess | +0.225 | +0.018 | +0.062 | +0.146 (0/1) | +0.062 (0/5) | +0.033 (0/5) |
| R (edge / within-word) | 0.14 | 0.01 | 0.09 | 0.15 (1/1) | 0.09 (1/5) | 0.07 (0/5) |
| Line reset (across / within) | 0.01 | 1.57 | 1.19 | 1.03 (0/1) | 0.19 (0/5) | 1.01 (0/5) |
| Word-pair MI excess | +0.082 | +0.056 | +0.047 | +0.555 (0/1) | +0.151 (0/5) | +0.089 (5/5) |
| Near-repeat excess | +29.4% | +22.5% | +7.3% | -41.9% (0/1) | +714.6% (0/5) | +1145.0% (0/5) |
| Types with a one-edit neighbor | 99.7% | 97.3% | 77.3% | 71.0% (0/1) | 92.5% (5/5) | 94.7% (5/5) |
| Halves MI / entropy | +0.259 | +0.281 | +0.168 | +0.347 (0/1) | +0.187 (0/5) | +0.123 (0/5) |
| Vocabulary drift (rho, p) | +0.25, p 0.005 | +0.17, p 0.005 | +0.24, p 0.005 | +0.33 (1/1) | +0.25 (5/5) | +0.22 (5/5) |
| Types per 10k tokens | 2,307 | 2,121 | 4,844 | 2,467 (1/1) | 4,889 (0/5) | 5,890 (0/5) |
| End lock MF | 0.814 | 0.715 | 0.453 | 0.496 (0/1) | 0.459 (0/5) | 0.349 (0/5) |
| Word-length CV (signs) | 0.354 | 0.327 | 0.410 | 0.386 (1/1) | 0.394 (5/5) | 0.448 (1/5) |
| Last-sign share R_last | 0.615 | 0.514 | 0.623 | 0.796 (0/1) | 0.624 (5/5) | 0.592 (5/5) |

### Verdict

Pliny 20-27 (decides): undecided. Apicius (replication): undecided.
