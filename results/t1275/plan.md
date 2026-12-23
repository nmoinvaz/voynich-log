# T1275 plan: independent recount of T686

Issue #878. Written before any count. Read so far: the issue, T686's `plan.md`, `report.md`, `tables.md`,
`gate.md`, finding F773, and the size, header and sha256 of the named text.

## Premise check

The named text, `voynich_phase6/data/timm_generated_text.txt` (sha256
`75e3bab72b7b9104d43efa048a17d53986df8f54088f9b4a2a9c9fb578c1bce2`), declares 1,200 lines.
T686's counts are on 4,800 lines: seeds 19, 1, 2, 3. Seeds 1, 2 and 3 are not in that file, and the issue forbids
a new generator run. Under the issue's rule the 4,800-line values are therefore checks that cannot run.

## What is counted

From the named text (seed 19) and from `dl/ivtff` (ZL3b, GC2a, IT2a), Python standard library only.

1. Seed 19: lines, words, types, mean word length, mean line length.
2. Openings: first glyph of the line; `ch` and `sh` are one glyph; `cth ckh cph cfh` count as `t k p f`; the eleven
   commonest openings of the text, plus `other`.
3. Units: 29-line pages for the generator; paragraphs for the Voynich pair test.
4. Pairs: each line with the next in the same unit. Null: the lines of a unit shuffled.
5. Eligible: expected count at least 5. p: two-sided, BH over eligible pairs. Excess: BH-p <= .05 and O > E.
6. Powered: the pair raised to 1.7 times expected in 20 shuffled copies and called in at least 16.
7. Same-opening O/E: adjacent lines on a page, observed same opening over the shuffled expectation
   (Voynich by Currier language A and B).
8. Opening MI z: plug-in MI of the two openings, 2,000 within-page shuffles, seed 586.

A blind first pass uses these readings. It is committed before any T686 or T677 code or log is opened. Steps the
reviewed files leave unstated are then listed in `unstated.csv`, and the numbers are judged under the code's
convention.

## Tolerances

- Exact values (counts from the text, eligible pairs, excess pairs from exact p values, O/E, analytic p values):
  equal after rounding to the digits T686 prints.
- Draw-based values: within 3 Monte Carlo standard errors.
  - MI z: SE is the standard deviation of z over 20 further runs of 2,000 shuffles (seeds 1001-1020).
  - Powered counts: each pair's detection rate r is estimated from 200 planted shuffles. P = P(Bin(20, r) >= 16).
    SE = sqrt(sum P(1-P)).
  - Excess counts or p values, if the convention draws them: SE from 20 repeats with other seeds.

## Deciding rows

| Row | T686 |
|---|---:|
| Timm 4,800 eligible, powered, excess | 116, 60, 0 |
| Timm own paragraphs powered, excess | 36, 0 |
| Nearest o>p O/E, BH-p | 1.41, .056 |
| Timm 4,800 same-opening O/E, MI z | .991, 10.29 |
| Voynich excess pairs ZL3b, GC2a, IT2a | 10, 7, 8 |
| Voynich same-opening O/E A, B | .387, .579 |

Not deciding: the seed 19 values (64 eligible, 13 powered, same-opening 1.036, MI z 2.37, text statistics), the
other seeds, the Voynich gate (51 powered) and MI z, and the shortages.

## Decision rule

supported if every deciding value matches; refuted if one fails under the reviewed convention, with a concrete case;
undecided if a check cannot run and none fails.

## Exploratory, after the counts are committed

If other tasks' stored generator lines rebuild T686's exact text (matched by the sha256 it records), the 4,800-line
values are recounted on it. This is labeled exploratory and does not change the verdict.
