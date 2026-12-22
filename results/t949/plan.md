# T949 plan

The rule is the one filed on issue #552. This file fixes what the rule leaves open. It is written
before the gate runs and before the real word order is scored.

## Reading

* Pages: `$L=B` (or A), P loci, at least two slots. Slots are the words of lines without `<%>`,
  less each line's first and last word.
* `<->` splits words, `<~>` is removed without a split, the first alternate reading is taken. A
  word that is not all `a-z` keeps its slot and is never a form.
* A deletion pair with no matched placebo pair on its page is left out of both terms.
* Natural text is read as runs of `a-z` after lowercasing, as in the pilot. Other letters split a
  word, which matters most for German.

## Numbers

* Each random step has its own generator: numpy's, seeded with 64 bits from `Random(f'949:{label}')`.
* `sd` and `p` come from 10,000 within-page shuffles. `p = (1 + #{|V_null| >= |V|}) / 10001`.
* A call is `|V| >= .015` with `p <= .01`. "Refuted" in a gate arm is `|V| + 1.96 sd < .025`.
* Gate arms use one ZL3b B null, since every shuffled copy holds the same words per page.
* Drift arms: within each page, words are sorted by a uniform draw plus `b` times their count of
  the glyph. `b` is found by bisection so the glyph's share of all glyphs is 1.6 points higher in
  the bottom half of the slots than in the top half.

## Natural control

"Any text's mean |V| >= .01" is read as the size of the mean V over a text's 10 stretches:
control-failed if it reaches .01 for any text. The mean of |V| over the stretches is reported
beside it. The coordinator approved this reading before the gate ran and before any statistic on
the manuscript. The other reading cannot be passed with no effect present, because one stretch has
an sd of up to .019.
