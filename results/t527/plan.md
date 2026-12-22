# T527 plan: labels written round a ring from the upper left

Written before any scoring. Data: `dl/ivtff/ZL3b-n.txt` only. Voynich-only.

## Hypothesis

A 15th-century scribe writing a ring of labels clockwise from the upper left started with a
distinct opening for the first label, and either kept label length or shortened it as the free arc
of the ring ran out.

## Units

- Ring set: the 32 rings of T517 (`t517_ring_origin.parse` + `build`): runs of 4+ loci of one L/R
  type with a clock on every locus; 28 on the 12 zodiac pages, 4 on f69r, f69v, f70r1.
- Position = index in ZL locus order within the ring (1 = first locus, the label after the gap).
- Label text = the locus text after the clock. Cleaning follows `vx.lines`: `[a:b]` takes `a`,
  `{..}` keeps its content, other `<..>` tags dropped, `.` `,` and `<->` split words.
- A label with any character left outside a-z after cleaning (`?`, `@NNN;` extended glyphs, `'`)
  is unreadable. It keeps its position but is left out of both statistics; counts are reported.
- Glyphs = `vx.glyphs` (EVA tokenizer): `cth ckh cph cfh ch sh` are single glyphs, else one letter.
- Length = glyph count of the whole label, spaces excluded (multi-word labels count all words).
- Gallows = glyph k, t, p, f or the benched cth, ckh, cph, cfh.
- Commonest opening glyph of a ring = most frequent first glyph over its readable labels (ties: all
  tied glyphs count). It does not change under the permutation.

## Tests (rule fixed in the task)

1. Length trend. Statistic = mean over rings of the Spearman rho of glyph count against position
   (midranks), weighted by the number of readable labels. Null: labels permuted within each ring
   (positions kept), 200000 draws. Two-sided p.
2. Opening. Indicator for a label = first glyph is a gallows or the ring's commonest opening glyph.
   Statistic = number of rings whose first readable label has indicator 1, compared with the share
   at other positions. Because ring totals are fixed, the null (labels permuted within each ring)
   is exact: independent Bernoulli(k/n) per ring, so the Poisson-binomial law is used. Two-sided p
   (probability of outcomes no more likely than the observed count).
   A ring whose first locus is unreadable is skipped for this test (its first readable label is not
   the first label).

Bonferroni over 2: alpha = .005.

## Controls (run first, kept even if failed)

- C1 planted shrinking: 400 synthetic ZL-format files with the real rings, each ring's real labels
  permuted within the ring (kills any real trend), then each label's final glyphs trimmed by
  floor(s)+Bernoulli(frac s), s = (position-1)/(n-1) (expected -1 glyph from first to last, at least
  1 glyph kept). Read back through the same parser and scorer. Pass: p < .01 in >= 90%.
- C2 unplanted: same files without trimming. False alarm share at p < .01 and p < .005 should be
  near nominal (<= .02 at .01).
- C3 (added for test 2) planted opening: permuted labels, first label of each ring gets its first
  glyph replaced by a glyph that is neither gallows nor the ring's commonest opening glyph (a
  distinct, rare opening). Pass: p < .005 in >= 90%. Unplanted false alarms from C2 reuse.
  Blind spot to report: a gallows-only effect cannot move the union indicator.

If C1 fails, the Voynich is not scored and the verdict is control-failed. If C3 fails, test 2 is
reported as untestable and the verdict rests on test 1.

## Verdict rule

| Result | Verdict |
|---|---|
| either p < .005 with the hypothesised sign (rho < 0 for test 1; fewer or more gallows/commonest openings counted as "distinct" for test 2) | favored |
| both p > .2 | refuted |
| otherwise (or p < .005 with rho > 0, i.e. lengthening) | undecided |

Anything computed after seeing the scores (word counts, gallows-only share, per-section split,
ordering by angle, other position models) is labeled exploratory and is not used for the verdict.

## What would favor it over the strongest alternative

The strongest alternative is that label length and first glyph are set by the label's content or
by the page's text habits with no dependence on where in the ring it sits (the within-ring
permutation null). A negative pooled rho, or a first label unlike the others, beyond that null
favors an order effect. It does not separate shrinking for lack of room from a scribe tiring or
the label lists following a source order.
