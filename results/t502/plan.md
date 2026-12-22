# T502 plan: one chart limited to heads present on both sheets (exploratory)

Written before any scoring. Sheet, walk, line rule and measures are T455's, T467's, T486's and T500's, imported.
**Exploratory:** the restriction was chosen after seeing T500's five chartless B ending glyphs.

## Hypothesis (the scribe's process)

The chart on the desk is drawn only with prefix heads that his sheets both have. In T500 a glyph sent to head "c" had
no row on B's sheet, so after a, cph, f, g and r the B scribe's finger just moved as usual and those junctions lost
their coupling. Drawn from shared heads only, every ending glyph on either sheet has rows on both, so B's junction
coupling and traits should no longer pay for the missing rows.

## Chart

r4 rebuilt by T486's rule (seed "t486-4864-<glyph>", uniform draw) over the sorted heads of A's prefix column that
B's prefix column also has ("empty" counts as a head). Ending glyphs: those of A's and B's sheets together.
Heads and rows come from each sheet's own prefix list. The draw is over a shorter list, so other glyphs may also change
head; that is part of the change and is listed.

## Settings

As T500: s .2, jump. A at j .15. B grid j_B = .15, .20, ..., .60, seeds 455-459. j_B is the grid value whose median
B edge MI excess is closest to Voynich B's (+.250); ties to the lower j. Misses play no part in the fit.

## Controls (run first, kept whether or not they fail)

1. With all of A's heads (T500's chart) the code reproduces T500's committed B texts at j .35 (five seeds) and T486's
   A texts at j .15 byte for byte.
2. Coverage: every ending glyph of A's sheet has rows on A and B, and every ending glyph of B's sheet has rows on B.
3. Legality: every word of every run splits into prefix, core and suffix on its sheet.

Any failure: control-failed, nothing further is scored or saved.

## What would favor it over the strongest alternative

Strongest alternative: the 5 misses on B come from the sheet and walk (word-pair MI, near-repeat, halves MI, drift,
types per 10k), not from the five chartless glyphs, and any other chart of the same kind would move them as much.

- Favoring: at the fitted j_B, B misses at most 3 (two below T500's 5), the missed traits include fewer of T500's
  five, edge excess within 25% of Voynich B's, and the change is outside the spread over other chart draws (below).
- Against: B misses at the fitted j_B stay at 5 or more, with the same traits.
- Otherwise inconclusive. No verdict beyond "exploratory" is given; the above is read off the table, not tuned.

## Spread over chart draws (exploratory, run after the main grid)

Charts r1, r2, r3, r5 (T486 seeds 4861-4863, 4865), each drawn over all of A's heads (T500 route) and over shared heads,
B at j .30, .35, .40, seeds 455-459. This shows how much misses move when only the draw changes.

## Reported (no rule)

12 T448 traits and `gates.py` gates for each j_B on the grid (misses per seed, per-trait miss counts, edge excess,
singletons, h2 chars/glyphs, line reset), j_A/j_B, A's five seeds, and the changed assignments. Best cell's B texts
saved as `.lines.jsonl` with `.layout.json`. "Best" = the fitted j_B.
