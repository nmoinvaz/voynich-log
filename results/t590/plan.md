# T590 plan: section A has its own pen habits, held out by alternate leaves

Issue #206. Written and committed before any measure of the new halves was read. Only the page lists and word counts
below were printed.

Not a blind design. T572, T578, T580 and T581 showed that A misses coupling at the setting chosen on B, T579's stricter
cap put A in band, and T588 printed the Voynich values for halves split by quire parity (B's halves differed on 3
traits). The scribe was also built with the whole Voynich in view: the page layout (both halves) and the tables are
T581's and are not refitted here. "Held out" covers only the choice of x and p_h.

## Hypothesis (the scribe's process)

The scribe is T581's: the Latin Bible, his card deck and four tables on the desk. He lifts his pen by the glyph he just
wrote, stops a written word at two half-units, and with chance x runs on to three. p_h is the chance of a lift inside a
table entry. The claim: A was written with its own x and p_h, and settings chosen on every other leaf of each quire fit
the leaves between them.

## Leaf rule

Running-text (paragraph) pages of ZL3b, by Currier language `$L`, quire from `$Q`. A leaf is one folio number; all its
pages (r, v and foldout panels) go to the same half. f85 and f86 are two folio numbers and so two leaves. Within each
section and quire, leaves are taken in `t459_hands.page_info()` order among those with running text of that section: the
1st, 3rd, 5th, ... are half 1 (fitted), the 2nd, 4th, ... half 2 (judges). The count restarts at half 1 in every quire,
so a quire with an odd number of leaves gives half 1 the extra one. Conjugate leaves of a quire can fall in different
halves. `pages.json` holds the page lists.

| Section | Quire | Half 1 leaves | Half 1 words | Half 2 leaves | Half 2 words |
|---|---:|---|---:|---|---:|
| A | 1 | f1 f3 f5 f7 | 741 | f2 f4 f6 f8 | 772 |
| A | 2 | f9 f11 f14 f16 | 586 | f10 f13 f15 | 455 |
| A | 3 | f17 f19 f21 f23 | 726 | f18 f20 f22 f24 | 700 |
| A | 4 | f25 f28 f30 | 401 | f27 f29 f32 | 477 |
| A | 5 | f35 f37 | 348 | f36 f38 | 247 |
| A | 6 | f42 f45 | 422 | f44 f47 | 330 |
| A | 7 | f49 f52 f54 | 597 | f51 f53 f56 | 497 |
| A | 8 | f58 | 747 | - | 0 |
| A | 15 | f87 f89 | 836 | f88 f90 | 540 |
| A | 17 | f93 | 238 | f96 | 140 |
| A | 19 | f99 f101 | 710 | f100 f102 | 684 |
| A | all | 58 pages | 6,352 | 56 pages | 4,842 |
| B | 4 | f26 | 180 | f31 | 211 |
| B | 5 | f33 f39 | 488 | f34 f40 | 465 |
| B | 6 | f41 f46 | 434 | f43 f48 | 519 |
| B | 7 | f50 | 192 | f55 | 226 |
| B | 8 | f57 | 87 | f66 | 406 |
| B | 13 | f75 f77 f79 f81 f83 | 3,171 | f76 f78 f80 f82 f84 | 3,615 |
| B | 14 | f85 | 453 | f86 | 1,197 |
| B | 17 | f94 | 176 | f95 | 356 |
| B | 20 | f103 f105 f107 f111 f113 f115 | 5,772 | f104 f106 f108 f112 f114 f116 | 5,048 |
| B | all | 39 pages | 10,953 | 43 pages | 12,043 |

Quire numbers are letters counted from A = 1 (M = 13, T = 20). Quire 8 gives A only one leaf (f58).

## Generated text is cut to the target half's pages

Each text is generated into the full section layout, as T581 did (same pages, paragraphs and lines, about 11,000 words
for A and 23,000 for B). It is then measured on the pages of the target half only, by page index: half 1 for the fit,
half 2 for the verdict. So target and text have the same pages and about the same word count. This is the only measure
that decides. Full-section values are also stored in the JSON and decide nothing. The reader and the other soundness
checks run on the whole text.

## Measures and bands

The Voynich side of a half is `t550_budget.voynich`'s, run on that half's pages only: the 12 T448 traits, split share
(`t252_joins`), gates edge excess, singletons and h2, and near-repeat excess. Run on the whole section it must give
T581's values.

Bands are the harness's: a trait matches within max(25% of the target's value, the fixed floor) (floors: edge, R .02;
reset .15; word MI .01; near .05; one-edit, halves .03; types 300; end lock, CV, R last .03), and drift matches on drifts
or not (rho >= .1 and p < .01). **The band for the Voynich halves control is around half 1**, as in T588: a trait differs
when half 2 is outside it. The other direction is printed and decides nothing.

## Grid and choice (per section, fit seeds 480-482, against half 1)

x in {0, .1, .25, .5}, p_h in {.025, .05}: 8 cells, 24 texts per section. x = 0 is a cap of two half-units. Per cell,
medians over the three seeds; the reader is the lowest. Errors are relative to the half-1 value.

- **Eligible**: gates edge excess within 20%, split share within 15% and singletons within 15%.
- **Pick**: among eligible cells, fewest median misses of the 12 traits. Ties go to the smaller sum of the errors of edge
  excess and split share, then the smaller p_h, then the smaller x (T581's order).
- **Fallback**, if none is eligible (the issue names none; T581's is used): the same order among cells with types, edge
  excess, split share and singletons all within 25%; failing that, the cell with the smallest of the largest of those
  four errors. The report says which tier chose.

## Verdict (seeds 950-954 at each section's cell, against half 2)

A section holds if: the edge trait and the R trait are each in band on at least 4 of 5 seeds; median types and median
singletons within 10%; median split share within 25%; median misses B at most 1, A at most 2.

- **control-failed**: any control fails, or any text is under 98.5% recovery, shares a spelling, changes an edge or has a
  word over the limit.
- **favored**: both sections hold.
- **refuted**: A's chosen cell misses the edge trait on at least 4 of 5 verdict seeds.
- **undecided** otherwise.

## Controls, run first, and abstaining

1. T581 B seed 910 (x .5, p_h .025) reproduced byte for byte, lines and layout, with the recorded reader share.
2. The half-1 and half-2 Voynich values of every trait, side by side per section. **If 3 or more of the 12 traits differ
   in either section, the split is too noisy: the task stops and nothing is generated for the grid.** The whole-section
   values must equal T581's.
3. Reader >= 98.5% on the control text and every later text.

A failed control means no verdict on the hypothesis.

## Seeds and code

Fit 480-482, verdict 950-954, not replaced or added. The two sections use the same seeds. A text with no unambiguous
spelling is recorded as undecodable and its cell cannot be picked. Anything chosen after seeing results is labeled
exploratory.

`scripts/t590_section_leaves.py` imports T588's measure, grid, choice and verdict functions and edits nothing.
Run: `PYTHONHASHSEED=0 nice -n 10 python3 -P -s -B`, at most two processes, plaintext `vx.bible`, the first 60,000 words
of the Latin Bible (Genesis on).

## Can the evidence go both ways?

Yes: A at its own cell may or may not come into the edge band, and the half-2 check may fail for a cell that fits half 1.
The control can also stop the task before either.
