# T875: does the gallows that opens a B paragraph go with how its body is spelled?

**Refuted.** Bodies under different opening gallows are no further apart in glyph shares than the same
pages give with the gallows letters shuffled (ZL p .42, IT2a p .44). An exchange of one glyph pair in
half the body words would have been found. One in a quarter of them is found about 3 times in 4.

![t875](t875.svg)

## Verdict

Head p <= .01 would mean a link; p > .05 in both readings refutes it.

| Bodies labeled by | ZL bodies | ZL T / shuffle mean | ZL p | IT2a bodies | IT2a T / shuffle mean | IT2a p |
|---|---:|---:|---:|---:|---:|---:|
| own opening gallows (rule) | 400 | 1.02 | .42 | 405 | 1.01 | .44 |
| next paragraph's gallows (placebo) | 280 | 0.62 | .98 | 288 | 0.67 | .96 |
| next eligible paragraph's gallows (no verdict) | 311 | 0.74 | .90 | 315 | 0.65 | .97 |

The placebo sits low: only 2% (ZL) and 4% (IT2a) of shuffles give a smaller T. The two readings are
nearly the same text, so this is one low draw, not two. It does not enter the call.

## Gate (committed before any true or next-head score)

| Arm | Passes if p <= .01 in | ZL | IT2a |
|---|---|---:|---:|
| shuffled gallows, unplanted | at most 5 of 200 | 1 | 4 |
| shuffled gallows, plant in half the words | at least 19 of 20 | 20 | 20 |

## Plants of known size (after the score)

100 runs each on shuffled gallows. T over its shuffle mean, and runs with p <= .01.

| Plant | ZL median | ZL found | IT2a median | IT2a found |
|---|---:|---:|---:|---:|
| none | 0.97 | 2 | 1.02 | 1 |
| 25% of body words | 1.82 | 80 | 1.88 | 73 |
| 50% of body words | 3.93 | 100 | 3.88 | 100 |

## Does the body echo the head letter?

The statistic merges all body gallows into one sign, so this is a separate side number with no verdict.
t share of body k + t, plain or benched:

| Paragraph opens on | ZL all pages | ZL pages with t and k heads | IT2a all pages | IT2a pages with t and k heads |
|---|---:|---:|---:|---:|
| t | .35 | .30 | .34 | .31 |
| k | .27 | .30 | .26 | .29 |
| p | .32 | .31 | .33 | .32 |
| f | .35 | .24 | .34 | .22 |

Over all pages, t-headed bodies use more t than k-headed ones. On pages that have both, the two are
alike. The first gap is page style.

## Limits

- A key that changes which words are used, but not these glyph shares, is missed.
- p heads are 250 of 400 bodies and t heads 103, so this is mostly p against t. k (32) and f (15) are
  small.
- Currier A is not tested: too few paragraphs.
- A link the size of the 25% plant, or weaker, is not excluded.

## What ran

`scripts/t875_run.sh fixture|gate|score|scale`, exit 0 each. All four were rerun with and without `-I`,
byte-identical.

- The score recomputes T for the true gallows in plain Python. It matches to 1e-9.
- The fixture's untied made-up corpus sits at p .011. Over 400 such corpora, p <= .01 came up 2 times
  and p <= .05 25 times, so that is a low draw and not a bias.
- No `<%>` lacked a `<$>`.
- The placebo takes the paragraph that comes next on the page. The pilot took the next eligible one;
  both are above.
