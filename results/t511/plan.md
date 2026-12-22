# T511 plan: one cipher scribe, deck and habits fitted on A only

Issue #127. Written and committed before any T511 run.

## Hypothesis
A and B are one cipher system. The B scribe differs only in how strictly he follows the chart. A deck
and a fusion rate fitted on A alone, with q fitted on B's coupling only, then give B's one-off words,
their splits and its traits without any deck fitted on B.

## The scribe
He has the Latin Bible on the desk, the six Naibbe tables, chart r2 and a 52-card deck in which some
tables' cards are more common than others. He draws a fresh card at each line start. Writing quickly,
he now and then runs a cipher word into the one before it. The second scribe takes the same desk and
the same deck, and differs in how often he picks the table by the chart instead of by the card.

## Already seen
This is not a blind design. T504 showed A singletons near Voynich A at s .625 and f .09 to .12, and B
split share near 26% there at q .70, under the 25% band (floor 30.9%). So a favored result is unlikely
before the run. It stays possible only if the A fit lands elsewhere or q changes the splits. A refuted
result (B singletons under 55% or 7 or more misses) is also possible.

## Fixed parts
- Chart r2, m .25, fixed card order (T490's deck family), fresh card at line starts.
- Plaintext: the first 56,000 letters of `vx.bible("Latin")` (the first 60,000 words, Genesis on).
- q_A .50.
- Fit seed 489. Verdict seeds 490 to 494.
- Run with `PYTHONHASHSEED=0 python3 -P -s -B`.

## Fit on A alone
- Grid: s over T504's `S_GRID` (0 to 2 in steps of .125, and 3); f over 0, .03, .06, .09, .12, .18.
- Loss at seed 489, against Voynich A:
  |singletons - V| / V / .10 + max(|h2c - V|, |h2g - V|) / .15.
  Each term is 1 at the edge of its band.
- Take the setting with the smallest loss (ties: smaller s, then smaller f) on which the reader
  recovers at least 99% of A's letters at seed 489. Settings it cannot read are skipped in loss order.
- Nothing from B is used.

## Fit on B
Only q, over T484's grid (.50 to 1.00 in steps of .05), at seed 489 with A's s and f: the q whose edge
MI excess is closest to Voynich B's (ties: smaller q). No other B figure is used.

## Reader, fixed now
T504's reader, imported from `scripts/t504_deck_fusion.py` without change. He knows the key: deck,
chart, q, m and f.

## Controls, run first
1. The code reproduces saved texts byte for byte: T504's s .625, f .12 texts (A and B, seed 470) and
   T509's B seed 480.
2. The reader recovers at least 99% on every verdict seed, A and B.

If either fails, the verdict is control-failed and the verdict seeds are not scored.

## Rule
B, medians of seeds 490 to 494, against Voynich B (ZL paragraph text).
- Favored: singletons within 10% (relative), split share within 25% (relative), h2 within .15 bit in
  characters and in glyphs, and median T448 misses at most 4.
- Refuted: median misses 7 or more, or median singletons under 55%.
- Otherwise undecided.

Also reported, deciding nothing: A's misses, gates and split share, and the `gates.py` measures.

## Abstaining
A failed control gives no verdict. Seeds are not replaced or added. Anything chosen after seeing
results is labeled exploratory.
