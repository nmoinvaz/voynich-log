# T588 plan: section A has its own pen habits, checked on pages held back

Issue #204. Written and committed before any measure of the Voynich halves was read. Only the page lists and word counts
below were printed.

Not a blind design. T572, T578, T580 and T581 showed that A misses coupling at the setting chosen on B, and T579's
stricter cap put A in band. The scribe was also built with the whole Voynich in view: the page layout (both halves) and
the tables are T581's and are not refitted here. "Held back" covers only the choice of x and p_h.

## Hypothesis (the scribe's process)

The scribe is T581's: the Latin Bible, his card deck and four tables on the desk. He lifts his pen by the glyph he just
wrote, stops a written word at two half-units, and with chance x runs on to three. p_h is the chance of a lift inside a
table entry. The claim: A was written with its own x and p_h (less run-on, a different lift), and settings chosen on half
of each section's pages fit the other half.

## Split

Running-text (paragraph) pages of ZL3b, by Currier language `$L`. Quire number from `$Q` (A = 1, B = 2, ... T = 20).
Half 1 is the odd quires and is fitted; half 2 is the even quires and judges. `pages.json` holds the same lists with
quires and word counts.

- A half 1: 78 pages, 7,776 words, quires 1 3 5 7 15 17 19: f1r f1v f2r f2v f3r f3v f4r f4v f5r f5v f6r f6v f7r f7v f8r f8v f17r f17v f18r f18v f19r f19v f20r f20v f21r f21v f22r f22v f23r f23v f24r f24v f35r f35v f36r f36v f37r f37v f38r f38v f49r f49v f51r f51v f52r f52v f53r f53v f54r f54v f56r f56v f87r f87v f88r f88v f89r1 f89r2 f89v2 f89v1 f90r1 f90r2 f90v2 f90v1 f93r f93v f96r f96v f99r f99v f100r f100v f101r f101v f102r1 f102r2 f102v2 f102v1
- A half 2: 36 pages, 3,418 words, quires 2 4 6 8: f9r f9v f10r f10v f11r f11v f13r f13v f14r f14v f15r f15v f16r f16v f25r f25v f27r f27v f28r f28v f29r f29v f30r f30v f32r f32v f42r f42v f44r f44v f45r f45v f47r f47v f58r f58v
- B half 1: 38 pages, 8,689 words, quires 5 7 13 17: f33r f33v f34r f34v f39r f39v f40r f40v f50r f50v f55r f55v f75r f75v f76r f76v f77r f77v f78r f78v f79r f79v f80r f80v f81r f81v f82r f82v f83r f83v f84r f84v f94r f94v f95r1 f95r2 f95v2 f95v1
- B half 2: 44 pages, 14,307 words, quires 4 6 8 14 20: f26r f26v f31r f31v f41r f41v f43r f43v f46r f46v f48r f48v f57r f66r f66v f85r1 f85r2 f86v4 f86v6 f86v5 f86v3 f103r f103v f104r f104v f105r f105v f106r f106v f107r f107v f108r f108v f111r f111v f112r f112v f113r f113v f114r f114v f115r f115v f116r

The halves are unequal (A 7,776 against 3,418 words, B 8,689 against 14,307). In B, half 1 holds quire 13 and half 2
quire 20.

## Measures and bands

The Voynich side of a half is `t550_budget.voynich`'s, run on that half's pages only: the 12 T448 traits, split share
(`t252_joins`), gates edge excess, singletons and h2, and near-repeat excess. Run on the whole section it must give
T581's values.

**Bands stay as the harness has them and are not scaled with size**: a trait matches within max(25% of the half's value,
the fixed floor) (floors: edge, R .02; reset .15; word MI .01; near .05; one-edit, halves .03; types 300; end lock, CV,
R last .03), and drift matches on drifts or not (rho >= .1 and p < .01). The relative part follows the half's value by
itself. Floors and the 10%, 15%, 20% and 25% limits are the issue's and the harness's; widening them for a small half
would be a choice made after the fact and would make "favored" easier.

## Text size

Generated texts are laid into the full section layout (A about 11,000 words, B about 23,000), as T581 did, and measured
whole. The targets are halves. So size alone can move the comparison: types per 10k and singletons fall as a text grows
(types are counted on the first 10,000 words, and a half of A has fewer), and so split share, one-edit neighbors,
halves MI, R last and drift's p value also depend on size. This is worst for A half 2.

**Secondary, deciding nothing:** every generated text is also measured on its own pages that correspond to half 1 and to
half 2 (same pages, about the same word count as the target). Cell choice and verdict checks are repeated with these, at
the seeds already generated. No text is added for it.

## Grid and choice (per section, fit seeds 480-482, against half 1)

x in {0, .1, .25, .5}, p_h in {.025, .05}: 8 cells, 24 texts per section. x = 0 is a cap of two half-units. Per cell,
medians over the three seeds; the reader is the lowest. Errors are relative to the half-1 value.

- **Eligible**: gates edge excess within 20%, split share within 15% and singletons within 15%.
- **Pick**: among eligible cells, fewest median misses of the 12 traits. Ties go to the smaller sum of the errors of edge
  excess and split share, then the smaller p_h, then the smaller x (T581's order).
- **Fallback**, if none is eligible (the issue names none; T581's is used): the same order among cells with types, edge
  excess, split share and singletons all within 25%; failing that, the cell with the smallest of the largest of those
  four errors. The report says which tier chose.

## Verdict (seeds 930-934 at each section's cell, against half 2)

A section holds if: the edge trait and the R trait are each in band on at least 4 of 5 seeds; median types and median
singletons within 10%; median split share within 25%; median misses B at most 1, A at most 2.

- **control-failed**: any control fails, or any text is under 98.5% recovery, shares a spelling, changes an edge or has a
  word over the limit.
- **favored**: both sections hold.
- **refuted**: A's chosen cell misses the edge trait on at least 4 of 5 verdict seeds.
- **undecided** otherwise.

## Controls, run first

1. T581 B seed 910 (x .5, p_h .025) reproduced byte for byte, lines and layout, with the recorded reader share.
2. The half-1 and half-2 Voynich values of every trait, side by side per section. A trait differs when half 2 is outside
   the band around half 1 (half 1 is the fit target; the other direction is also printed and decides nothing). **If 3 or
   more of the 12 traits differ in either section, the split is too noisy: the task stops and nothing is generated for
   the grid.** The whole-section values must equal T581's.
3. Reader >= 98.5% on the control text and every later text.

## Seeds and code

Fit 480-482, verdict 930-934, not replaced or added. The two sections use the same seeds. A text with no unambiguous
spelling is recorded as undecodable and its cell cannot be picked. Anything chosen after seeing results is labeled
exploratory.

`scripts/t588_section_habits.py` imports T581 and T580 and edits nothing.
Run: `PYTHONHASHSEED=0 nice -n 10 python3 -P -s -B`, at most two processes, plaintext `vx.bible`, the first 60,000 words
of the Latin Bible (Genesis on).

## Can the evidence go both ways?

Yes: A at its own cell may or may not come into the edge band, and the half-2 check may fail for a cell that fits half 1.
The control can also stop the task before either.
