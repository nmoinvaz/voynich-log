# T557 plan: which pen lift drives edge coupling, between table entries or inside them

Issue #173. Written and committed before any T557 text was generated or scored.

## Hypothesis (the scribe's process)

The cipher scribe has the Latin Bible, six tables and a deck of cards on the desk, as in T544 and T546. He writes one
table entry at a time, as one whole word or as a prefix half and a suffix half. He can lift his pen at two places:
between two entries, and at the meeting point inside an entry. At one of them he looks at the glyph he has just written
and lifts if it looks like a word ending. At the other he lifts by habit, without looking. Which place he looks at
should decide whether edge coupling and R come down to the Voynich.

## Arms

| Arm | Between entries | Inside an entry (meeting point) | Grid |
|---|---|---|---|
| inside (arm 1) | blind, p_w .85 | prefix half's last glyph: p_f if final, else p_o | p_f {.95, .5} x p_o {.1, .3} |
| between (arm 2) | entry's last glyph: p_f if final, else p_o | blind, p_h .1 | p_f {.95, .85} x p_o {.1, .3} |

The final set is T546's (y n r l m g b u), recounted from Voynich B by T546's rule. p_h has the single value .1, so arm
between's 2 x 2 is p_f x p_o and needs no second axis.

## Code

T546's `place`, `decode`, `recover` and `generate` are imported, and T544's `halves`, `readings` and `measure`. Only
T546's `chance` function is replaced, for the scribe and the reader alike. The reader is told the arm and its chances.

Line width follows the expected number of spaces per unit:
- **inside**: T544's formula, with p_h set to the mean chance at the meeting point: p_o + (p_f - p_o) times the share
  of prefix halves ending in a final glyph, counted on the first 20,000 units of the unrevised spelling stream.
- **between**: T546's sum over the first 20,000 units, each at the chance its last glyph gives, plus p_h per pair.

## Controls, run first

1. **inside** at p_f = p_o = .1 (blind .85 / .1) reproduces `results/t544/{B,A}_seed660` byte for byte, lines and layout.
2. **between** at p_f .85, p_o .3 and p_h 0 reproduces T546's cell arm, `results/t546/cell/{B,A}_seed680`, byte for byte.
3. The reader recovers the same share of letters on those four texts as `t544.json` and `t546.json` record.
4. T518's three classifier controls pass; T529's ratio on the Voynich is .95 (A) and 1.09 (B); T541's regular-join
   share is 8.2% (A) and 6.8% (B).
5. The reader recovers at least 99% of the letters on the control texts and on every verdict text.
6. On every text no spelling is shared between letters on any table and no entry has a changed edge.

A failure of 1, 2, 3, 4 or 6, or of 5 on a control or verdict text: control-failed, nothing scored for the arm concerned
(both arms for 4).

## Fit

B only, seeds 480-482. Eligible cells: all three readings at 99% or more, and median split share within 25% of
Voynich B (41.2%), relative. Among them, fewest median T448 misses; tie to split share closest to 41.2%, then larger
p_f, then smaller p_o. A is not used. An arm with no eligible cell cannot meet the rule; its verdict seeds are still run,
at the cell with all readings at 99% and the split share closest to 41.2%, and marked as such.

## Verdict (issue #173)

Seeds 750-754, B and A (held out), at each arm's chosen cell. An arm **passes** if in both sections the T448 edge trait
is in band on at least 4/5 seeds, the R trait is in band on at least 4/5 seeds, and the median split share is within 25%
of that section's Voynich value (A 33.2%), relative.

- **favored**: exactly one arm passes. It names the boundary whose glyph-tied lift is enough.
- **refuted**: both pass or neither does.
- **control-failed**: a control fails for either arm.

The reader bar of 99% also applies to the verdict texts.

## Can the evidence go both ways?

Yes. Neither arm has been run at these cells with these meeting-point and between-entry chances apart. This is not a
blind design: T544's and T546's results on the same plaintext and target are known and suggested the question. T546's
cell arm predicts that arm between is near the Voynich on edge and R at low split share; whether p_h .1 moves either is
not known.

## Settings

T546's: r2, m .25, fixed card order, s 2, edge-keeping strict quire revisions r .05, card habit h .4, f 0, q .70 (B)
and .50 (A). Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.
`PYTHONHASHSEED=0`, `python3 -P -s -B`.

## Also reported, deciding nothing

Per arm, section and seed: the 12 T448 traits, edge MI excess, R, split share, singletons, types per 10k, word-length CV,
T529 ratio, reader accuracy. Verdict texts in `results/t557/`, grid texts in `results/t557/grid/`.

## Abstaining

Seeds are not replaced or added. A seed with no unambiguous spelling writes no text: control-failed. T529's ratio
abstains where a class has under 30 one-off words. Anything chosen after seeing results is labeled exploratory.
