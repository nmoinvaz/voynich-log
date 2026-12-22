# T525 plan: nearest spelling chosen only inside the table the chart gives

Issue #141. Written and committed before any T525 text was scored.

This is not a blind design. It was set up after T509 (F575) and T521 (F589) were known.

## A premise found false before any run
The Naibbe table file (`naibbe_tables.csv`) has 414 rows and 414 distinct codes. A table holds exactly one
spelling for a letter in each role (single letter, prefix, suffix). "The nearest spelling within the table
the chart gave" is therefore always the only spelling there. The issue's habit can never change a word.

The issue asks to count how often the table offers one spelling. The expected count is every time.

## Reading 1, the issue's rule
- With probability h the habit takes the scribe. He looks in the table just chosen, finds one spelling and writes it.
- The suffix of a pair keeps its own card, as before: the chart does not give the suffix's table.
- Checks: every h gives texts byte-identical to h 0; the count of habit occasions with no choice.
- Verdict: the issue's rule is applied and printed. If the texts are identical at every h, the run cannot
  favor the hypothesis, and it is reported as untestable, not as evidence about a habit that never acted.

## Reading 2, not the issue's rule
Declared here, before any scoring, because reading 1 cannot act. It keeps the issue's aim: the habit never
overrides the chart.

- The chart names a table: the scribe obeys. Where only a card would name the table, the habit may take its
  place: he picks, from all six tables, the spelling nearest a word he just wrote.
- A single letter after a chart choice: one spelling, no choice.
- A pair after a chart choice: the chart's prefix stands; the suffix is chosen among the six tables.
- A line start, or the .30 of words where the chart is not followed: prefix, suffix or single letter are
  chosen among all six tables.
- The chart's own coin (q) is drawn as before. The card is not drawn when the habit chooses.
- Allowed pairs pass the Naibbe word check. If the chart's prefix allows none, all pairs are allowed.
- Distance, window (last 5 words of the page) and ties (more recent word, then heavier card) as T521.

It has its own verdict by the same rule. It does not decide the issue's hypothesis.

## Settings
- B: r2, q .70, m .25, fixed card order, s 2, f .06 (T509).
- A, held out: r2, q .50, s 0, f .06 (T489), with the h chosen on B.
- Plaintext: the first 56,000 letters of `vx.bible("Latin")` (the first 60,000 words, Genesis on).
- The h coin has its own generator, so h 0 leaves every other draw unchanged.

## Grid and choice
- h in .1, .25, .5, 1 on B, fit seeds 480 to 482.
- Chosen: among h with the reader at 99% or more on all three seeds, the one whose median near-repeat
  excess is closest to Voynich B's. Ties take the smaller h. If none is eligible, .1 is run for the record.
- Verdict seeds: 560 to 564, B and A. h 0 is run on the same seeds as a baseline.

## Reader
T504's reader, unchanged. He knows deck, chart, q, m and f, not h.

## Controls, run first
1. h 0 reproduces T509's B texts (seeds 480 to 484) and T489's A texts (seeds 1 to 5) byte for byte,
   under both readings.
2. The near-repeat measure can see the effect: T521's planted near-repeats (rate .2) in T509's B texts give
   an excess above 0 on all five seeds.
3. The reader recovers at least 99% on every verdict seed, B and A.

A failed control gives control-failed, and nothing further is scored.

## Rule (from the issue)
Medians. Edge excess is `gates.py edge_excess` within lines.
- Favored: near-repeat excess within 25% of Voynich and edge excess within 25% of Voynich in both A and B,
  with median T448 misses in B at most 3.
- Refuted: no h gives B near-repeat excess above 0 with edge excess within 25% and the reader at 99% or more
  (fit seeds).
- Otherwise undecided.

## Abstaining
Seeds are not replaced or added. Anything chosen after seeing results is labeled exploratory.
