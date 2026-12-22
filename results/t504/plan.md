# T504 plan: run-together words on a deck fitted to each section's common-word share

Issue #120. Written and committed before any T504 run.

This test was designed after T497's scores were seen. B's fitting target (the share of tokens in
types used five or more times, "5+") differs from T490's (h2), so B's h2, singletons and split share
are not tuned. It is still a design informed by those scores.

## The scribe
He has the Latin Bible on the desk, the six Naibbe tables, chart r2 and a 52-card deck. Each Currier
scribe favored some cards. Writing quickly, he now and then ran a cipher word into the one before it.
As T489: m .25, fresh card at line starts, q .50 (A) and .70 (B). The plaintext is the first 56,000
letters of `vx.bible("Latin")` (the first 60,000 words, Genesis on).

## Seeds
- Deck fit and the f grid: seed 469, not used before.
- Verdict: seeds 470 to 474, not used before.

## Deck fit, per section, at f = 0
- T490's deck family and fixed rank order (alpha, beta1, beta2, beta3, gamma1, gamma2): share is
  Greshko's weight x rank^-s, rounded to 52 cards with at least one of each.
- Grid s = 0, .125, .25, ... 2 (steps of .125), and 3.
- Each section takes the s whose 5+ share is closest to its Voynich value (A 65.4%, B 75.6%). Ties:
  smaller s. Nothing else is used.

## Choosing f
Grid f = 0, .03, .06, .09, .12, .18 on the fitted decks. On A: among passing rates that keep both h2
within .15, the smallest sum of relative distances of singletons and split share. B is held out.
A rate is passing if the reader recovers at least 99% on both A and B at seed 469.

## Reader, fixed now
T489's reader (best reading of each line by dynamic programming over splits and tables) with two
changes. He knows the key: the deck, the chart, q, m and f.

1. **Table prior follows the chart.** For a cipher word whose left neighbor on the line ends in a
   glyph of class c (y, n, l, r, other), the chance of table t for a unigram or prefix is
   q x [t is the chart's table for c] + (1 - q) x deck share of t. At a line start it is the deck
   share. A suffix is always the deck share. A run-together token's second word takes c from the
   glyph before the split.
2. **Four-letter language model.** P(c | three letters) = (n4 + P3(c | last two)) / (n3 + 1), where
   n4 and n3 are counts in the same Latin words 20,001 to 60,000 (j as i, v as u) and P3 is T489's
   trigram with add-.1 smoothing. A line starts from three blanks.

Unchanged: the unique-restoration rule for the altered final glyph with prior m, the split prior
f / (1 - f), and no pruning.

## Controls, run first
1. The code reproduces saved texts byte for byte: T490's f = 0 decks (A s 0, B s 2) and T497's
   f = .06 B texts, seeds 1 to 5.
2. The reader recovers at least 99% on both layouts at seed 469; rates that fail are dropped. If no
   f > 0 passes: control-failed.
3. **Every verdict seed** (470 to 474, both layouts, f = 0 and the chosen f) recovers at least 99%.
   If any fails, the verdict is control-failed.

Reported beside control 1, deciding nothing: what the new reader recovers on T497's B f = .06 texts.

## Rule
B at the chosen f, medians of seeds 470 to 474.
- Favored: singletons within 10% of Voynich B (relative), split share within 25% (relative), h2
  within .15 bit in characters and in glyphs, and median T448 misses at most 4.
- Refuted: B's split share at seed 469 stays under half of Voynich B's at every f in the grid.
- Otherwise undecided.

Also reported: the `gates.py` measures (edge MI excess, singletons, H1, h2), line reset and the T448
traits. Anything chosen after seeing results is labeled exploratory.
