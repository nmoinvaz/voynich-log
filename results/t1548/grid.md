## Voynich loader grid: pair counts (target A 9,675 / 1,443; B 20,572 / 2,385)

| loci | comma | braces | `?` | A within | A across | B within | B across | match |
|---|---|---|---|---:|---:|---:|---:|---|
| all | break | discard | delete | 9,777 | 1,701 | 21,251 | 2,712 |  |
| all | break | discard | drop | 9,741 | 1,692 | 21,189 | 2,707 |  |
| all | break | keep | delete | 9,792 | 1,701 | 21,254 | 2,712 |  |
| all | break | keep | drop | 9,756 | 1,692 | 21,192 | 2,707 |  |
| all | delete | discard | delete | 8,964 | 1,701 | 19,559 | 2,712 |  |
| all | delete | discard | drop | 8,928 | 1,692 | 19,498 | 2,706 |  |
| all | delete | keep | delete | 8,976 | 1,701 | 19,560 | 2,712 |  |
| all | delete | keep | drop | 8,940 | 1,692 | 19,499 | 2,706 |  |
| P | break | discard | delete | 9,758 | 1,443 | 20,701 | 2,395 |  |
| P | break | discard | drop | 9,722 | 1,443 | 20,645 | 2,395 |  |
| P | break | keep | delete | 9,773 | 1,443 | 20,704 | 2,395 |  |
| P | break | keep | drop | 9,737 | 1,443 | 20,648 | 2,395 |  |
| P | delete | discard | delete | 8,952 | 1,443 | 19,070 | 2,395 |  |
| P | delete | discard | drop | 8,916 | 1,443 | 19,014 | 2,395 |  |
| P | delete | keep | delete | 8,964 | 1,443 | 19,071 | 2,395 |  |
| P | delete | keep | drop | 8,928 | 1,443 | 19,015 | 2,395 |  |

Cells matching all four counts: 0


## Reviewed convention (read from the reviewed loader after the grid was saved)

| braces | A within | A across | B within | B across | match |
|---|---:|---:|---:|---:|---|
| discard | 9,675 | 1,443 | 20,572 | 2,385 | MATCH |
| keep | 9,637 | 1,443 | 20,530 | 2,384 |  |

## Voynich edge MI excess under the reviewed convention (R=300)

| braces | Text | Within pairs | Across pairs | Within excess | Across excess | Share % | Convention seeds |
|---|---|---:|---:|---:|---:|---:|---|
| discard | A | 9,675 | 1,443 | +0.1303 (0.0187) | -0.0082 (0.0032) | -6.4 (2.7) | +0.119 / -0.010 / -9% |
| discard | B | 20,572 | 2,385 | +0.2480 (0.0161) | +0.0199 (0.0021) | 8.1 (1.0) | +0.250 / +0.016 / 6% |
| keep | A | 9,637 | 1,443 | +0.1323 (0.0181) | -0.0069 (0.0032) | -5.3 (2.6) | +0.143 / -0.009 / -6% |
| keep | B | 20,530 | 2,384 | +0.2489 (0.0164) | +0.0193 (0.0020) | 7.8 (1.0) | +0.259 / +0.019 / 7% |
