# T567 plan: the scribe enciphers a whole sheet at one sitting and reuses what lies open before him

Issue #183. Written and committed before any T567 text was made or scored.

## Hypothesis (the scribe's process)

The cipher scribe of T535 takes a bifolio from a stack and writes all four sides at one sitting, both partner leaves.
When the habit takes him (chance h .4), he does not think back over his last five words only. He looks over the open
sheet and reuses the spelling he finds there. Partner leaves then share their choice of cards, and should be alike,
as in the Voynich (partner excess -12.12).

## Can the evidence go both ways?

Yes. A sheet-long memory can lock each sheet into its own spellings, or it can track the last few words much as the
five-word memory does and leave the excess near T554's -1.11. Both outcomes are reachable.

## Memory rule, fixed

- **On the sheet:** every spelling the scribe has already written on the current bifolio, all sides and foldout
  panels of both leaves, in writing order. A run-together word counts each of its spellings on its own, as in T535.
  A spelling drawn and then redrawn at a line end does not count. Pages under 30 words are on the sheet too.
- **Cleared** when he takes the next sheet. It is no longer cleared at each new page.
- **Picking a card:** T535's rule (T525, card reading), unchanged. The chart names a table or not; among the
  spellings then allowed he takes the one fewest glyph changes from any spelling on the sheet, and on a tie the one
  matching the most recently written. With nothing yet on the sheet he draws as usual.
- **h** stays .4.

Foreseen: on a full sheet an exact match is usually there, so the habit mostly reuses the spelling last used on the
sheet for those letters.

## Fixed design

- **Writing order** as T554: quires in binding order, sheets shuffled within each quire with `random.Random(seed)`,
  first-half leaf then second-half leaf, recto then verso. The text is put back in binding order before scoring.
- **Tables:** T535's, revised per quire (r .05). The issue names T535's scribe and takes from T554 the stack order.
  T554's per-sheet table revisions are not used.
- **Everything else** is T535's: s 2, edge-keeping strict revisions, f .08, m .25, q .70 (B) and .50 (A), Latin Bible
  (`vx.bible`, the first 60,000 words, Genesis on). T554 and T535 are imported, not edited. The memory is swapped in
  by replacing the deque that `t521_nearest_spelling.place` asks for at each page.
- **Seeds** 820-824, A and B. One book per seed is A plus B. No other arm.

## Measures

- Partner excess and nesting slope by T554's `sheet_stats` (T303's code), A and B pooled.
- Drift, the 12 T448 traits and miss lists, `gates.py` edge excess, singletons and h2, word types per 10k (the T448
  `types` trait), reader accuracy.

## Controls, run first

1. Memory of five words, per page, through this script's swapped-in deque, binding order: T535 B seed 610 byte for
   byte (lines and layout).
2. T554's partner-excess code on the Voynich gives -12.12.
3. Reader recovers at least 99% of the letters on every verdict text (checked after writing, before scoring).

Any failure: control-failed, nothing scored.

## Decision rule (issue #183)

- **Favored** if partner excess is inside -16.59 to -7.72 on at least 3 of 5 seeds, nesting slope below +6.47 on every
  seed, the drift trait matches on at least 3 of 5 seeds in A and in B, and median T448 misses are at most B 1, A 2.
- **Refuted** if partner excess is inside on at most 1 of 5 seeds.
- **Undecided** otherwise.

## Abstaining

Seeds are not replaced or added. A seed with no unambiguous spelling writes no text: control-failed. Anything chosen
after seeing results is labeled exploratory.
