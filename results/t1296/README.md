# T1296: independent recount of T590

**Verdict: supported.** All 324 deciding values match at the printed places. T590's own verdict
(refuted: section A's chosen cell misses edge on 4 of 5 seeds; section B holds) follows from its rule.
checks.csv asks every row to match at the printed places, which is stricter than plan.md's three
standard errors for drawn values; the code's seeded draws can be repeated.

## Matched

| Value (half 2) | Voynich | Scribe, median of 5 |
|---|---:|---:|
| B edge excess | +.251 | +.268 |
| B R | .137 | .157 |
| B types per 10k | 2,612 | 2,586 |
| B split share | 30.3% | 33.1% |
| A edge excess | +.140 | +.183 (+.173 to +.191) |
| A split share | 25.3% | 14.7% |

Half words are A 6,352 / 4,842 and B 10,953 / 12,043. Edge is in band on 1 of 5 seeds in A and 5 of 5
in B, R on 2 and 5. Median misses are 4 and 1. One trait differs between halves in each section (A
word MI, B drift). Every row is in checks.csv.

## Failing

One non-deciding row. results/t590/reading.md:13 says B's scribe has "about 48%" split share on the
full layout. The median of the five seeds is 48.5%, which prints as 49%; their mean is 48.1%.

## Blind first pass

Half words, split share, singletons, edge excess (within tolerance) and the edge and split band calls
matched before any code was read. R (.153 against .137) and types (3,014 against 2,612) did not: the
plans do not define them. The other traits and the miss counts were not computed blind, so for those
this recount checks the arithmetic under T590's conventions, not an independent definition. See
first_pass.md and unstated.csv.

## Text slips

* findings.csv:663 (F662): "edge +.268 against +.251, R .157 against .137, both in band 5/5" and
  "+.173 to +.191 against +.140, in band 1/5". The edge figures are the gates edge excess, but the
  band counts are on the T448 edge trait (B +.233 against +.226). The counts happen to agree.
* findings.csv:663 (F662) and issue #899: "types 2,586 against 2,612" are types per 10,000 words. The
  raw half-2 count for the Voynich is 3,014.
* results/t590/reading.md:13: "about 48%", above.

## Not recounted

The fit grid and everything read from it (cell choice, tiers, "best 29% off", the three A cells,
reading.md lines 3-8, t590.svg), the T581 byte control, reader recovery, and F662's note on F664.

## What ran

From the worktree root, one process each, Python 3.14.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1296_recount.py OUT.json` (twice) | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1296_checks.py OUTDIR` (twice) | 0 |
| `cmp` of the two first-pass outputs, the two checks.csv and the two second_pass.json | 0 |

The issue names surface-laptop-4 and Python 3.10; this ran on the Mac. A plan search printed one line
of results/t588/plan.md before the counts, worded as in T590's plan; no other T588 output was opened.
