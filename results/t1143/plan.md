# T1143 · Independent recount of T1007

Hypothesis: T1007's counts follow from its stated rule when recomputed by a
runner who did not write T1007.

## Inputs read before any count

Only `results/t1007/README.md` and `results/t1007/plan.md` were read for the
rule. While reading, the head of `decision.csv`, `gate.csv`, `score.csv`,
`coverage.csv`, `cells.csv` and `trials.csv` was also printed by accident, so the
target numbers (and the first rows of the cell table) were visible. No T1007
script was read or imported. `scripts/t442_ivtff.py` (the reader the plan names)
is read only after the first count is written to `counts_own.csv`.

## Rule as I rebuild it

1. Files: `ivtff/ZL3b-n.txt`, `ivtff/IT2a-n.txt`, each on its own.
2. Pages: name fully matches `f[0-9]+[rv]`, minus f101r and f101v. A record is a
   locus line whose type (after the comma) starts with `P`. Records are kept in
   file order per page. Pages with fewer than 8 P records are dropped.
3. Rank: n = P records on the page, empty ones included. k = floor(n/4). First
   k = top, last k = bottom, both outer. The rest is middle.
4. Line: a nonempty P record. Length = number of native units. Flag = 1 if any
   unit is `?`. End bit = 1 if the raw line holds `<$>`.
5. Stratum = (page, (length-1)//10, end bit). Informative: a (outer) > 0,
   b (middle) > 0, 0 < d (flagged) < a+b.
6. X = outer flags over informative strata. Under the null each stratum's outer
   flag count is hypergeometric (weight C(a,x) C(b,d-x)); strata are independent.
   Expected = sum d*a/(a+b). p = exact inclusive upper tail P(X >= observed),
   by integer convolution. Cutoff = smallest c with P(X >= c) <= .05.

## Unstated steps and my defaults (fixed before counting)

| Step | My default |
|---|---|
| Glyph units cth ckh cph cfh ch sh | one unit per EVA letter (cth = 3) |
| Apostrophe | not a unit |
| `[a:b]` | first alternative |
| `{..}` | drop braces, keep letters |
| `@NNN;` high code in text | one unit |
| `<!..>` comments and `#` lines | removed |
| other `<..>` tags | removed (after `<$>` is read and `<->`, `<~>` are noted) |
| commas, `.`, `<->`, `<~>` | word breaks; they carry no units |
| whitespace | removed |
| fRos and other non-matching pages | excluded by the page rule |

Length is a unit total, so word splitting cannot change any count. Only the
unit definition, the `?` test and the empty-record test can.

After my count I read T442's reader. Where it differs from my default I recount
under T442's convention, with my own code, and judge the verdict under T442's
convention (per the task notes). Both counts are kept.

## Checks and tolerances (written before any count)

Exact, must match T1007's README digit for digit:

| Item | ZL3b | IT2a |
|---|---:|---:|
| Pages in full sample | 162 | 162 |
| Cells in full sample | 798 | 815 |
| Full lines top / middle / bottom / all | 831 / 1,904 / 831 / 3,566 | 831 / 1,903 / 831 / 3,565 |
| Full marked lines top / middle / bottom / all | 20 / 25 / 20 / 65 | 12 / 15 / 15 / 42 |
| Informative pages | 33 | 25 |
| Informative cells | 42 | 29 |
| Informative lines top / middle / bottom / all | 154 / 345 / 115 / 614 | 79 / 173 / 57 / 309 |
| Informative marked lines top / middle / bottom / all | 19 / 21 / 16 / 56 | 12 / 14 / 11 / 37 |
| Outer observed X | 35 | 23 |
| Cutoff | 33 | 23 |

Computed without draws (exact fractions); match if equal to the printed value
at its printed precision (expected 2 decimals, p 5 decimals):

| Item | ZL3b | IT2a |
|---|---:|---:|
| Expected outer | 25.91 | 17.42 |
| Upper p | .00666 | .03482 |
| Null size at cutoff (P(X>=cutoff)) | .02888 | .03482 |
| Exact power at 3x odds, cutoff 33 / 23 | .97046 | .89316 |

Draw based: Monte Carlo of N = 200,000 within-stratum shuffles, Random(1143),
ZL then IT. Estimates of the expected X and of P(X >= observed) with standard
errors. Match if T1007's printed expected and p each lie within 3 standard
errors of my estimate. As a self check, my exact values must also lie within
3 standard errors of my own estimate. Tolerance for p at N = 200,000: about
2e-4 (ZL3b) and 4e-4 (IT2a).

Not checked: T1007's null/plant call counts out of 200 (they depend on how
`Random(1007)` is turned into integer draws, which the plan does not state).

IT2a: report P(X >= 23), P(X >= 22), the cutoff and which side of .05 the
observed p is on. This does not decide the verdict.

## Controls (run first, output kept)

- C1: on a synthetic 9-record page with one empty record, each of the C(8,3)
  placements of 3 marked lines (and its reversal) gives the hand-derived outer
  count (k = 2).
- C2: the convolution tail equals exhaustive enumeration on 200 random small
  cell sets.
- C3: a mutated quarter (k = floor(n/3)) changes the observed X; the pipeline
  must notice.
If a control fails, the Voynich counts are not scored.

## Decision

supported: every exact count and every draw-free value matches and every
draw-based value is within tolerance. refuted: one fails under T442's
convention, with a concrete case (file:line in checks.csv). undecided: a check
cannot run. An unstated step is a plan defect, not a failing check.
