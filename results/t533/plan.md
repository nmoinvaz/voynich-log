# T533 plan: edge-keeping quire revisions plus the nearest-card habit

Issue #149. Written and committed before any T533 text was made or scored.
This is not a blind design: T530 (F600) and T525 (F598) were known, and both parts were chosen for what they fixed.

## Hypothesis (the scribe's process)

On the desk: six tables, a deck of cards, the chart, and the last five words he wrote on this page. For each new
quire he copies the tables and alters some entries by one glyph, leaving each entry's first and last glyph (T530).
Writing a word, he follows the chart where it applies. Where only a card would name the table, with chance h he
instead takes the spelling nearest one of those five words (T525, card reading).

## Where each part acts

For each letter or pair, in order:
1. Chart -> card. The chart's coin is drawn as before. A chart-named table is never overridden.
2. With chance h the habit takes the card's place. It chooses among the six tables **as revised for the quire in
   use**, and allowed pairs are judged by that quire's tables (its word check).
3. The T466 modifier (m .25) alters the last glyph of some words, checked against the same quire's tables.
4. Fusion (f .06) runs words together.

The five words in view are kept across a quire boundary only within a page; the view empties at each page, as in T521.
T521 caches the list of allowed spellings per letter. Each quire's desk gets its own cache, so that no spelling of an
earlier quire's table is offered.

## Can the evidence go both ways?

Yes. T525 card misses word-pair MI, near-repeats, drift and sometimes types in B; T530 misses word-pair MI,
near-repeats and halves MI. The join could leave one or two misses, or the habit's extra types and the revisions'
could add up to five or more.

## Controls (first)

1. h 0, r .05 reproduces `results/t530/B_seed590` (lines and layout) byte for byte.
2. h .5, r 0 reproduces `results/t525/card_B_seed560` (lines and layout) byte for byte.
3. The reader (T504's, holding every quire's tables; he does not know h) recovers at least 99% on every verdict seed.
   Every quire's tables keep each entry's first and last glyph and share no spelling between letters.

A failed control: control-failed, and nothing is scored past it. Verdict texts are written and read before any of
them is scored.

## Run

- B: q .70, m .25, s 2, f .06 (T509). A, held out: q .50, m .25, s 0, f .06 (T489). r .05.
- Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.
- Grid h in {.25, .33, .4} on B, fit seeds 480-482. Chosen: among h with the reader at 99% or more on all three,
  the one whose median near-repeat excess is closest to Voynich B's; ties take the smaller h.
- Verdict seeds 600-604, B and A, at the chosen h. No baseline is rerun; earlier runs are quoted for comparison.
- `PYTHONHASHSEED=0`, `python3 -P -s -B`, 2 processes, `nice -n 10`.

## Rule (from the issue)

Misses are of the 12 T448 traits, taken as the median over the five verdict seeds.
- favored: B misses <= 2 and held-out A misses <= 4, with the reader at 99% or more.
- refuted: B misses >= 5.
- undecided otherwise.

## Abstaining and labels

No seed is replaced or added. If no h is eligible on the fit seeds, no verdict seed is run: control-failed.
Gates, drift rho, near-repeats, split share and T518's slot-regular shares are reported and decide nothing. T518's own
controls run first; if they fail, its shares are not reported. Anything chosen after seeing results is exploratory.
