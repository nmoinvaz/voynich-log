# T1739: recount of T296

## Verdict: supported

All 23 deciding rows in checks.csv pass under the reviewed code's conventions.
The seeded counts, deltas and interval ends come out as printed.

| Text | Lines | Same-indicator pairs | Delta | 95% interval |
|---|---:|---:|---:|---|
| Voynich B | 2204 | 5579 | -0.029410 | -0.044650 to -0.014737 |
| Voynich A | 1082 | 733 | -0.050960 | -0.081547 to -0.011089 |
| filler, seeds 21-23 | 6612 | 14095 | -0.005390 | -0.012208 to 0.001583 |
| planted | 6612 | 14095 | -0.022055 | -0.028874 to -0.015123 |

The committed loader (brace letters kept) reproduces the values. Deleting brace letters does not
(B 2206 lines, 5563 pairs, -0.030; A 1087, 745, -0.046).

## Limits of the independence

- The statistic, loader, distance and planted key are rewritten in scripts/t1739_recount.py.
- The filler generator is not rewritten. It is imported through t295_common.Scribe and reads
  ~/Source/voynich-research.
- The blind first pass (blind.log) did not reproduce the values: B -0.014, A -0.016. The row does
  not define the distance D. unstated.csv lists this and the other unstated steps.
- The interval tolerances did not come into play, since the seeded values match.

## Beside the verdict (not deciding)

- Filler gate over 20 other seed triples (spread.csv): the filler interval includes 0 in 9 and lies
  above 0 in 11. It never lies below 0. The gate as written would fail on most of those triples,
  on the side opposite to the claim. The planted interval lies below 0 in all 20.
- The row says "per page". The code pools sums over pages. Exploratory, after the counts
  (explore.csv): the per-page deltas of B, averaged with equal page weights, give
  -0.002 (-0.035 to 0.038) over 81 pages; weighted by same-indicator pairs they give
  -0.029 (-0.043 to -0.015). The B result depends on that weighting. A behaves alike:
  -0.021 (-0.068 to 0.024) against -0.041 (-0.076 to -0.000).

## Text slips

1. findings.csv line 299 (F298): "a planted per-line key rewriting 30% of words". Each word after
   the first is drawn with probability .3, but a rewrite changes it only if it holds the source
   glyph. 9.0% of those words change (main.csv). tasks.csv line 297 words it correctly.
2. results/t296.log is empty.
3. results/t296.md line 1 does not say that sums are pooled over pages, against the per-page rule
   in tasks.csv line 297. F298 does record it.

## What ran

From the repository root, Python standard library, one process at nice -n 10,
PYTHONDONTWRITEBYTECODE=1. Exit codes are in runs.log for the repeats.

| Command | Exit |
|---|---:|
| python3 scripts/t1739_blind.py > results/t1739/blind.log | 0 |
| python3 scripts/t1739_recount.py main > results/t1739/main.csv | 0 |
| python3 scripts/t1739_recount.py spread > results/t1739/spread.csv | 0 |
| python3 scripts/t1739_explore.py > results/t1739/explore.csv | 0 |
| python3 scripts/t1739_checks.py | 0 |

The first try of the main run stopped with exit 1: importing the blind script ran it, and the
scribe's imports expect command-line paths. Both were fixed before any judged value was printed.

runs.log: second runs of main and spread compare equal with cmp, as do main runs under
PYTHONHASHSEED 0 to 4.

The positive control (planted) is printed ahead of the manuscript rows in main.csv.
