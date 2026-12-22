# T820 · Could the opening-tie statistic see a tie in generated text?

Exploratory, after the F764 and F777 verdicts. Plan: [plan.md](plan.md). Controls: [controls.md](controls.md). Data: [t820.csv](t820.csv), seeds: [seeds.csv](seeds.csv).

Control 2 (planted counts, realized rate within 25% of the target for rates >= 5, none at 0): **pass**.

## Median MI z per planted rate (bar 5; 0.8 of Voynich 12.2 A, 9.3 B)

| Generator | Section | 0% | 2% | 5% | 10% | 15% | 20% | 30% | Voynich |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| T666 w 0 | A | -0.2 | -0.5 | 1.3 | 4.4 | 10.0 | 15.8 | 26.4 | 15.3 |
| T666 w 0 | B | 0.3 | 1.5 | 2.2 | 7.1 | 12.8 | 19.5 | 32.1 | 11.6 |
| T666 w 2 | A | 1.7 | 1.4 | 3.4 | 7.2 | 12.6 | 17.9 | 27.1 | 15.3 |
| T666 w 2 | B | 2.5 | 3.4 | 4.9 | 10.1 | 16.4 | 21.0 | 35.0 | 11.6 |
| T683 before w 2 v 2 | A | 3.5 | 2.8 | 5.6 | 7.4 | 12.9 | 19.2 | 29.6 | 15.3 |
| T683 before w 2 v 2 | B | 4.0 | 5.5 | 6.0 | 12.3 | 18.6 | 25.2 | 34.0 | 11.6 |

## Seeds of 5 with MI z above the bar

| Generator | Section | 0% | 2% | 5% | 10% | 15% | 20% | 30% |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| T666 w 0 | A | 0 | 0 | 0 | 1 | 5 | 5 | 5 |
| T666 w 0 | B | 0 | 0 | 0 | 5 | 5 | 5 | 5 |
| T666 w 2 | A | 0 | 0 | 0 | 5 | 5 | 5 | 5 |
| T666 w 2 | B | 0 | 1 | 2 | 5 | 5 | 5 | 5 |
| T683 before w 2 v 2 | A | 0 | 0 | 3 | 5 | 5 | 5 | 5 |
| T683 before w 2 v 2 | B | 1 | 3 | 4 | 5 | 5 | 5 | 5 |

## Tie size reached (pooled seven-pair O/E, target 1.41; q above ch ratio, target 1.68 A, 1.71 B)

| Generator | Section | 0% | 2% | 5% | 10% | 15% | 20% | 30% |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| T666 w 0 | A | 0.96 / 0.91 | 1.07 / 1.16 | 1.18 / 1.64 | 1.35 / 1.84 | 1.48 / 1.94 | 1.51 / 2.09 | 1.70 / 1.99 |
| T666 w 0 | B | 0.99 / 0.92 | 1.09 / 1.06 | 1.14 / 1.46 | 1.24 / 1.60 | 1.35 / 1.66 | 1.46 / 1.62 | 1.54 / 1.67 |
| T666 w 2 | A | 1.12 / 1.13 | 1.23 / 1.14 | 1.34 / 1.51 | 1.42 / 1.65 | 1.50 / 1.85 | 1.58 / 1.83 | 1.71 / 1.88 |
| T666 w 2 | B | 1.17 / 1.07 | 1.18 / 1.31 | 1.24 / 1.45 | 1.36 / 1.66 | 1.43 / 1.64 | 1.48 / 1.62 | 1.60 / 1.63 |
| T683 before w 2 v 2 | A | 1.21 / 1.11 | 1.20 / 1.35 | 1.34 / 1.28 | 1.42 / 1.82 | 1.54 / 1.86 | 1.64 / 1.88 | 1.74 / 1.91 |
| T683 before w 2 v 2 | B | 1.16 / 0.63 | 1.19 / 1.38 | 1.29 / 1.50 | 1.35 / 1.62 | 1.45 / 1.60 | 1.49 / 1.72 | 1.60 / 1.64 |

Cells: seven-pair O/E / q above ch ratio, medians over five seeds. Realized planted share of later lines and the share that changed the opener are in the CSV.

## Verdict inputs

| Generator | Section | R*: seven-pair O/E reaches 1.41 | R*: q above ch reaches Voynich ratio | Smallest rate with MI z above 5 in 4 of 5 seeds | Smallest rate with MI z above 0.8 of Voynich in 4 of 5 |
|---|---|---:|---:|---:|---:|
| T666 w 0 | A | 15% | 10% | 15% | 20% |
| T666 w 0 | B | 20% | not reached | 10% | 15% |
| T666 w 2 | A | 10% | 15% | 10% | 20% |
| T666 w 2 | B | 15% | not reached | 10% | 10% |
| T683 before w 2 v 2 | A | 10% | 10% | 10% | 15% |
| T683 before w 2 v 2 | B | 15% | 20% | 5% | 10% |

Verdict by the plan's rule: **favored**.
