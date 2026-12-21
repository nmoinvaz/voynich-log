# T467 plan: a table walk with the prefix finger set by the glyph just written

Fixed before any scoring. Nothing was computed for this plan; sheet, seeds and measures are T455's.

## Hypothesis (the scribe's process)

On the desk lies T455's sheet (columns of prefixes, cores and suffixes, 200 rows each) and a small chart. The chart says,
for each glyph a word can end on, which prefix rows suit what follows. Before a word the scribe looks at the glyph he has
just written and, with probability j, puts his prefix finger on one of the suiting rows. Otherwise the finger stays or
moves as in T455. The core and suffix fingers are T455's. At the start of a line nothing stands to his left, so the prefix
finger goes to any row (a fresh draw).

If the Voynich was made this way, the habit supplies the edge coupling T455 lacked, and the line reset with it.

## The chart (link rule)

Built from the section's own words (ZL paragraph text). **This uses Voynich junction statistics**, as T461's fitted chart
did, so a match on edge coupling is partly fitted. Only the B score, with B's own sheet and chart, is scored; it is held
out from the choice of j, s and move, not from the chart.

- The head of a word is the first glyph of its prefix part, or "empty" when the prefix is empty.
- Over pairs of neighboring words within a line: for the previous word's last glyph g, a head h suits g when its share
  after g is higher than its share after any glyph (O/E > 1).
- The suiting rows are the prefix rows whose head suits g. He picks one of them uniformly, so common parts stay common.
- A glyph with fewer than 20 pairs, or with no suiting row, leaves the finger to the T455 rule.

The chart says nothing about the core column, so "empty" lumps together words that open on a bench or a gallows.

## Lines

Lines are wrapped while composing, by `scorecard.wrap_into`'s greedy rule, so that he knows where a line starts. A word
that does not fit opens the next line and gets a fresh prefix row. The width scale comes from a pilot run of the same
setting and seed composed without line breaks (mean word length over the Voynich's, as in T455). With j = 0 there is no
chart and no fresh draw, and the run is T455's.

The chart's choices use their own random generator, so the fingers' draws are T455's.

## Grid (24 settings)

j in {0.25, 0.5, 1.0} x s in {0.2, 0.4, 0.6, 0.8} x move in {jump, slide}. `jump` is T455's chosen move and `slide` the
next best; `step` is dropped. Seeds 455-459.

## Choice and scoring

As T455. T448's 12 traits (seed 448, targets from the section). Chosen on A: lowest median misses, then lowest mean, then
lowest mean distance in bands. B's sheet and chart are built from B's words and scored with the chosen setting, no
retuning.

## Controls (run and reported first)

1. Harness: Timm misses 7 traits in layout A and 4 in B.
2. j = 0, s = 0.6, jump, seeds 455-459 reproduces T455: the same misses per seed on A (from the grid) and on B (held out),
   and the seed 455 texts are byte-identical to `results/t455/`.
3. The habit does what it says: on A at s = 0.6, jump, the lowest edge MI excess (within lines) over the 5 seeds at j = 1
   is above the highest at j = 0.
4. Legality: every word written by any run splits into a prefix, core and suffix on the sheet.

Any failure: control-failed, nothing further is scored.

## Decision rule (from the issue)

On B, held out, median misses of the chosen setting over 5 seeds:

- favored if at most 3;
- refuted if 8 or more;
- otherwise undecided.

## Descriptive only

`gates.py` edge MI, edge excess, singleton share and h2 at equal token counts for the chosen setting (seed 455).

## Exploratory arm, outside the rule

One finger per word: for each word he moves one column's finger, picked at random, and leaves the other two (no s). The
chart acts on the prefix finger as above. j in {0, 0.25, 0.5, 1.0} x move in {jump, slide} on A; the best by the same
ordering is also scored on B. It cannot change the verdict.
