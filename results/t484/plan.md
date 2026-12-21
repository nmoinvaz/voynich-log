# T484 plan: Currier B as the same cipher with the chart followed more strictly

Written before any scoring.

## Hypothesis (the scribe's process)

A and B are one cipher on one desk: Greshko's six Naibbe tables, a card deck and T466's chart r2,
drawn up in advance. Before a word inside a line the scribe looks at the last glyph he wrote and,
with probability q, takes the table the chart gives; else he draws a card. The B scribe consults the
chart more often (higher q). That alone should double the coupling and leave the rest of B.

Fixed from T466: chart r2, final-glyph change m = .25, fresh card at line starts, Latin Bible
plaintext (56,000 letters, seed 461), gates, decoder and T448 harness.

## What was already seen (B is not untouched)

T466's exploratory table scored r2, m .25 on B at q .5, .8 and 1.0: edge .124 / .328 / .561,
singletons 50.0% / 50.3% / 47.8%. The B singleton gate needs 50.9%, and h2 in characters at q .5 is
.148 from B's against a limit of .15. So both gates sit at their thresholds, and either outcome can
still turn up in the untried q values, but a pass or fail there is a near-threshold one. A favored
result would be a weak one.

## Fit

Only q, on the grid .50, .55, ..., 1.00 (11 values), seed 461: the q whose B edge MI excess is closest
to Voynich B's at equal tokens (ties: lower q). Nothing else is tuned. The same is done on A,
descriptively, to state q for both Currier languages on one grid.

## Controls (run and reported first)

1. q = .5, seed 461: B gate measures equal T466's to 1e-9, the text is byte-identical to T466's saved
   one, and the T448 harness misses the same 5 traits.
2. Every q on the grid, A and B: the reader with the key recovers at least 99% of the letters.

If either fails: control-failed, nothing further is scored.

## Scoring and rule

The chosen q, B, seeds 1 to 5 (not the fitting seed). Each gate is judged on the median of the five
values (h2: both encodings). Trait misses are the median of the five miss counts out of 12.
Per-seed passes are reported.

- Favored: all four gates pass and median misses <= 4.
- Refuted: the h2 gate or the line-reset gate fails, or median misses >= 7.
- Otherwise undecided. A control failure abstains.

Anything added after seeing results is labeled exploratory.
