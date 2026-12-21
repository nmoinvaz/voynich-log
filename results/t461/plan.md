# T461 plan: Naibbe tables chosen by the glyph just written

Written before any scoring.

## Hypothesis (the scribe's process)

The scribe has Greshko's six Naibbe tables and a card deck on his desk, plus a small chart.
Before each new word he looks at the last glyph he wrote. With probability q he takes the table the
chart gives for that glyph; otherwise he draws a card. The second half of a bigram word is drawn by
card as usual. He writes the words into paragraphs and lines on the page.

Plaintext: first 56,000 letters of the Latin Bible (primary) and of the Italian Bible (second),
J as I, W as UU, K as C, respaced as in the archive control (random, 17/36). Reuse options off,
unambiguous bigrams on. Tables, respacing and decoder are imported from the archive.

## Grid (12 settings)

chart (2) x q (0.5, 0.8, 1.0) x line start (carry, fresh).

- Glyph classes of the last glyph: y, n, l, r, other.
- Charts are built from Voynich A paragraph text only (O/E of the next word's first glyph given the
  class, within lines). They are fitted on layout A on purpose; layout B is held out.
  - `tab`: one fixed table per class: the table whose 46 unigram and prefix entries have the highest
    mean log O/E for that class.
  - `hom`: per word, among the six homophones of the first letter, the one whose first glyph has the
    highest O/E for the class; ties broken by deck weight.
- `carry`: at a new line he looks at the last glyph of the line above.
  `fresh`: at a new line or paragraph nothing is to the left, so he draws a card.

If a bigram built with the rule's table is ambiguous, the second card is redrawn; after 20 failures
both cards are drawn at random.

Layouts: `scorecard.wrap_into` greedy wrapping into the Voynich A and B skeletons. Width scale =
mean glyphs per word of the first 20,000 words of the setting's carry stream over the Voynich mean.
`fresh` needs the line break to be known while enciphering, so the same greedy wrap runs inside the
enciphering loop; the script checks that it gives wrap_into's lines for `carry`.

## Controls (run and reported first)

1. Each setting, both languages, both layouts: decrypting the laid-out words with the tables recovers
   at least 99% of the plaintext letters they encode (position by position).
2. q = 0 on Latin, at each layout's token count, against the archive ciphertext cut to the same
   count: edge MI excess within .01, singleton share within .05.

If either fails: control-failed, and no setting is scored against the Voynich.

## Measures and rule

`scripts/gates.py`, at the layout's token count. Edge MI = `edge_excess` within lines (glyph
tokens). h2 = `gates.h2` with single EVA characters and with glyph tokens. Line reset = scorecard
`reset` trait (across / within), matched with `scorecard.match`.

A setting passes on a layout if all four hold: edge MI within 25% of Voynich; singleton share within
25%; h2 within .15 bit in both encodings; reset in band.

Best setting: chosen on layout A, Latin only: most criteria passed, ties by the smallest
|edge - V|/V + |singletons - V|/V. Layout B and Italian are reported as held out.

- Favored: some setting passes on layout A (Latin), and the best setting also passes on layout B.
- Refuted: no Latin setting on layout A puts edge MI and singleton share within 25% together.
- Otherwise undecided.

Then T448's 12-trait harness (`measures`, seed 448) on the best setting in both layouts, against
Timm (A 7, B 4 missed) and Naibbe (A 8, B 7).

One seed (461) per setting. Anything added after seeing results is labeled exploratory.
