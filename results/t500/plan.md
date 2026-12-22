# T500 plan: one unfitted chart for Currier A and B, B with its own j

Written before any scoring. Sheet, walk, line rule and measures are T455's, T467's and T486's, imported.

## Hypothesis (the scribe's process)

One small chart, drawn up in advance, lies on the desk for both Currier languages: beside each glyph a word can end on,
one prefix head. Each scribe has his own sheet of word parts. Before a word, with probability j, his prefix finger goes
to a row of his sheet with the head the chart gives for the glyph just written. The B scribe follows the chart more
often (higher j), as T484 found for the cipher's q.

## Settings

- **A:** chart r4 (T486, seed 4864, on A's sheet), j .15, s .2, jump. This was chosen after looking at T486's
  exploratory scan of A, so **A is not an independent test** here.
- **One chart:** the glyph-to-head assignment is A's r4 assignment, unchanged. A head is the first glyph of a prefix
  part, or "empty" for a row with no prefix part. On B's sheet, glyph g with head h goes to every row of B's prefix
  column whose head is h. A head with no row on B's sheet, or a B ending glyph that A's chart does not list, gets no
  entry: the finger then stays or moves as in T455. Both cases are reported.
- **B:** B's own sheet, s .2, jump, carried over from A. Only j_B is free.

## Fit

Grid j_B = .15, .20, ..., .60 (10 values), seeds 455-459 each. j_B is the value whose median B edge MI excess over the
five seeds is closest to Voynich B's (+.250, equal token counts); ties go to the lower j. Trait misses and gates play
no part in the fit. The grid contains no j below .15.

## Controls (run and reported first)

1. A's setting reproduces T486's five committed exploratory A texts byte for byte.
2. Legality: every word of every run (A, and all of B's grid) splits into a prefix, core and suffix on its sheet.

Any failure: control-failed, nothing further is scored or saved.

## Decision rule (from the issue)

"Within 25%" is |E - V| / V <= .25 for B's median edge excess at the chosen j_B. Misses are the median of the five
T448 miss counts out of 12, untuned.

- Favored: B misses at most 4 and edge excess is within 25%.
- Refuted: the j_B matches coupling (within 25%) and B misses 7 or more.
- Otherwise undecided. If no j_B on the grid gets within 25%, no j matches coupling and the rule abstains (undecided).

## Also reported (not part of the rule)

- `gates.py` singletons, h2 (characters and glyphs) and line reset for B at the chosen j_B, median of five seeds,
  judged by T461's pass marks (singletons within 25%, both h2 within .15 bit, reset match).
- j_A / j_B beside T484's q ratio (.50 / .70).
- A's five seeds at its fixed setting.

Anything added after seeing results is labeled exploratory.
