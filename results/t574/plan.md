# T574 plan: key-like lists as a junction order, null that keeps the glyph mix

Written before any scoring. Data: ZL3b only (`~/w190/dl/ivtff/ZL3b-n.txt`). Lists: T476's `orders.json`.

## Hypothesis

A 15th-century scribe working from a table or disc steps along it from the last stroke just written
to the start of the next word. If the lists on f57v, f49v and f66r give that order, the offset
`(rank(next word's first glyph) - rank(this word's last glyph)) mod L` is peaked along the list order.
T476 tested first-glyph to first-glyph steps against a random-order null that tracks the first-glyph
mix. Here the null permutes the words inside each line, which fixes the first-glyph mix, the
last-glyph mix and the line shape.

## Fixed readout

* Words: T476's loader (`t476_key_order.read_zl`, same cleaning, `P*` lines, `[a-z]+` words), run with the
  word kept whole. First glyph = first `song_check.TOK` token, last glyph = last token.
* Pairs: adjacent words in one line, both glyphs (this word's last, next word's first) on the list.
  Others are dropped; the scored share is reported.
* Statistic: plug-in entropy (bits) of the offset histogram, `mod L`, L = list length with placeholders
  (as T476). Low is the hypothesis. List order = index in `orders.json`; reversal changes no entropy.
* Evaluation: all `$L=A` pages and all `$L=B` pages, separately, key page left out
  (f57v, f49v, f66r, f76r respectively).
* Null: 2,000 within-line word permutations. `p = (1 + #{H_null <= H_key}) / 2001` (minimum .0005).
* f76r (L = 7): all 5,040 orders on the real text, ties counted as in `t476_f76r_exact.py`
  (`exact_p_le` = share of orders with H <= H_key, ties included), then the same within-line null.

## Decision rule (the coordinator's)

* Favored: any of the three long lists (f57v, f49v, f66r) has p < .001 in both A and B.
* Refuted: all six long-list tests have p > .05.
* Undecided: otherwise.
* f76r is reported, not part of the verdict.

## Strongest alternative, and one addition to the rule

The real text has a junction: the last glyph sets the next first glyph (STRUCTURE item 2, z 33 / 102).
A within-line permutation destroys it, so an order-free junction can lower H under the key order and
pass the rule with no list effect. The rule alone can't separate "the list orders the step" from
"the step exists". Added before scoring:

* Order check: H of the key order on the real text against H of 2,000 random orders of the same entries
  on the same real text, `p_order = (1 + #{H_rand <= H_key}) / 2001`.
* Rule-pass share: the share of 200 random orders that also pass the within-line rule on the real text.

"Favored" needs the rule and `p_order < .001` in both A and B for that list. A list that meets the rule
but fails the order check is labelled "junction without order" and the verdict is undecided.
The order check is my addition to the coordinator's rule and is reported as such.

## Controls (run first, kept whatever the outcome)

All on the real line shape and real word pool (first and last glyph kept together) of that language,
key page left out. 20 files per list and language.

1. Planted chain. Each word, with probability q after an on-list last glyph, takes a first glyph at
   +1 or +2 along the list order (a word drawn from the real words with that first glyph); otherwise a
   random real word. q = .2, .4, .8; pass = p < .001 in >= 18/20 files at q = .4 (per list, both A and B).
2. Wrong-order junction. The same chain along a random order, scored with the key order, q = .4.
   Diagnostic: the share passing the within-line rule shows how much the rule alone confuses junction
   with order. It does not gate scoring; it gates the reading of "favored".
3. i.i.d.: words resampled from the real words (first and last kept together), line shape kept, 200
   files per list and language, 500 permutations each. Pass = 3-8% of files with p < .05.

A list whose controls 1 or 3 fail is not scored. If none passes, the verdict is control-failed.

## Exploratory (labelled, not in the verdict)

Key page included; linear offset without wrap; f57v with `f` and `p` merged.

## Log

Before the controls ran, a pipeline check (pair counts against T476) also printed uncontrolled Voynich p-values with a throwaway seed. Nothing in the rule, controls or script was changed afterward. The scored run uses its own seeds and runs only after the controls.
