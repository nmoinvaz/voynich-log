# T490 plan: Currier B's table mix on top of the stricter habit

Issue #106. Written before any scoring.

## The scribe
He has the Latin Bible (first 56,000 letters, Genesis on), the six Naibbe tables, chart r2 and a
52-card deck. The B scribe follows the chart more often (q .70, T484) and his deck also holds some
tables' cards more often than others. A concentrated deck should concentrate the glyph mix and lower
h2.

## One-parameter family of decks
- Base deck (Greshko): alpha 20, beta1 8, beta2 8, beta3 8, gamma1 4, gamma2 4.
- A table's share is base x rank^-s, rank 1..6 in a fixed order, rounded to 52 cards by largest
  remainder with at least one card of each table.
- s = 0 ("uniform" extra weighting) is the base deck, so it is T484's text.
- Grid: s = 0, .25, .5, .75, 1, 1.5, 2, 3.
- Orders: the fixed order (alpha, beta1, beta2, beta3, gamma1, gamma2) and three random orders
  (Python `random.Random(4901..4903).shuffle`).
- Unchanged: chart r2, m .25, q .70 (B) and .50 (A), fresh card at line starts. The chart does not
  pass through the deck, so only drawn cards change (the free choices and every suffix).

## Fit
B: the deck whose h2 in characters is closest to Voynich B's, seed 461 (ties: smaller s, then the
fixed order). Nothing else is used to choose.

A: the same family and the same rule on Voynich A's h2 in characters, with q .50. A's deck is used by
T497 to choose the fusion rate. It has no part in this verdict.

## Controls, run first
1. s = 0: B text at seeds 1 to 5 byte-identical to T484's, seed 461 gate measures equal to T484's to
   1e-9; A text at seed 461 byte-identical to T466's.
2. Every deck, A and B: the reader with the key recovers at least 99% of the letters.
If either fails: control-failed, nothing is scored against the Voynich.

## Rule
The chosen B deck, seeds 1 to 5, medians. Gates as T484: edge MI excess and singletons within 25%,
h2 in characters and glyphs within .15 bit, line reset. Trait misses: median of five counts out of 12.
- Favored: all four gates pass and median misses <= 4.
- Refuted: no deck in the grid (seed 461, B) keeps both h2 within .15 bit and edge MI excess within
  25%.
- Otherwise undecided.

Also reported: the share of tokens covered by types used 5 or more times, against Voynich A and B.

## Already seen
At s = 0, B's h2 is .154 bit from Voynich B's in characters (limit .15) and singletons are .7 points
under the gate (T484). A very small shift passes both, so a favored result would be a weak one.
Anything chosen after seeing results is labeled exploratory.
