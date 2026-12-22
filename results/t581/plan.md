# T581 plan: he runs on to a third unit more often, and lifts inside an entry less often

Issue #197. Written and committed before any T581 text was generated or scored.

This is not a blind design. T580 (F650) showed that running on buys one-off words but that split share overshoots at
the rate that would restore them. T579 and T572 showed that a smaller p_h lowers split share and edge coupling.

## Hypothesis (the scribe's process)

The scribe is T580's: the Latin Bible, his card deck and four tables (chart r2) on the desk. He lifts his pen by the
glyph he just wrote (p_f .85, p_o .3, p_h between the two halves of an entry). He stops a written word at two
half-units, and with chance x, when that limit would force a space his hand did not give, runs on to three at the latest.
Here he runs on more often (x .5 to .75) and lifts inside an entry less often (p_h below .05). The claim is that this
holds one-off words, types, coupling and split share together in B.

## Code

`scripts/t581_runon_less_lift.py` imports `t580_soft_cap_run_on.py` and edits nothing. The scribe, the run-on rule, the
reader and the measures are T580's. Only the grid, the eligibility rule and the seeds change.

## Controls, run first

1. x .25, p_h .05 reproduces `results/t580/B_seed900` (lines and layout) byte for byte, with the recorded reader share.
2. The reader recovers at least 98.5% of the letters of the control text and of every later text.
3. As T580: no shared spelling between letters, no changed edge, no written word over 3 half-units.

A failing control is control-failed: it is reported and nothing more is scored.

## Grid and choice (B, fit seeds 480-482)

x in {.5, .75}, p_h in {.025, .0375}. Per cell, medians over the three seeds; the reader is the lowest. Errors are
relative to Voynich B.

- **Eligible**: gates edge excess within 20%, split share within 15% and singletons within 15%.
- **Pick**: among eligible cells, fewest of the 12 T448 traits missed. Ties go to the smaller sum of the errors of edge
  excess and split share, then the smaller p_h, then the smaller x (T580's order).
- **Fallback**, if none is eligible (the issue does not name one; fixed here): the same order among cells with types per
  10k, edge excess, split share and singletons all within 25%. Failing that, the cell with the smallest of the largest
  of those four errors.
- **Refuted** if no cell brings B types, singletons, edge excess and split share within 25% together. Verdict texts are
  still written at the picked cell; they are then exploratory and decide nothing.

A is held out: it takes no part in the choice.

## Verdict (fresh seeds 910-914 at the picked cell, B and A)

- **control-failed**: any text under 98.5% recovery, a shared spelling, a changed edge or a word over the limit.
- **refuted**: as above, on the B fit seeds.
- **favored**: in both sections the T448 edge trait and the R trait are each in band on at least 4 of 5 seeds, median
  types and median singletons within 10%, median split share within 25%, median misses B at most 1 and A at most 2.
- **undecided** otherwise.

If A misses edge and R again at the B-chosen cell, that is the fourth time (T572, T579, T580, T581) and the report says
so.

Also reported, deciding nothing: edge MI, R, word-length CV and mean, share of written words with 1, 2 and 3 half-units,
h2 (characters and glyphs), near-repeat excess, all 12 traits and per-seed misses.

## Can the evidence go both ways?

Yes. At x .5 and p_h .05 types, singletons and edge were within 10% and split share 21.5% high. A smaller p_h should
lower split share, but it also lowers coupling, and x .75 raises it. The four need not meet.

## Abstaining

Seeds are not replaced or added. A text with no unambiguous spelling is recorded as undecodable and its cell cannot be
picked. Anything chosen after seeing results is labeled exploratory.

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.
Run: `PYTHONHASHSEED=0 nice -n 10 python3 -P -s -B`, at most two processes.
