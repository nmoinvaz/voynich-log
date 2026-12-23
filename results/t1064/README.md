# T1064 · Quire 20 star classes and paragraph text

**Supported.** All eight [real rows](rows.csv) reproduce. No ZL test
reaches .0125. The closest is the comparison of words by dot presence.
Its IT2a result also misses the .05 confirmation threshold. T781 remains
exploratory. This review does not repeat the separate power study or
establish that star classes have no association with the text.

| Reading | Star feature | Text feature | Paragraphs | Features | Statistic | p |
|---|---|---|---:|---:|---:|---:|
| ZL3b | Points | Words | 214 | 120 | 143.7 | .0693 |
| ZL3b | Points | Bigrams | 214 | 108 | 102.2 | .5818 |
| ZL3b | Dot | Words | 191 | 116 | 141.9 | .0216 |
| ZL3b | Dot | Bigrams | 191 | 104 | 80.9 | .9043 |
| IT2a | Points | Words | 214 | 120 | 143.1 | .0724 |
| IT2a | Points | Bigrams | 214 | 109 | 98.0 | .6888 |
| IT2a | Dot | Words | 191 | 107 | 121.4 | .1435 |
| IT2a | Dot | Bigrams | 191 | 105 | 82.9 | .8672 |

[Checks against reference values](checks.csv) · [Coverage](coverage.csv)

The points frame contains 19 pages. Only 18 contain both classes.
The remaining page contributes to feature selection but has no within-page
class variation. The dot frame has 16 pages with both classes. IT2a lacks
one admitted locus, f106r.29, in both comparisons. The paragraph beginning
at f106r.27 still has 40 words and remains in both frames.

## Unstated steps

I counted six plan defects. The following choices reproduce the reviewed
source conventions.

| Step | Convention |
|---|---|
| ZL frame | Select Q=T and I=S using page headers. Start paragraphs on `<%>` and consume the latest preceding light, lightish, dark or darkish star note. Skip the first paragraph on each page. |
| Point and dot labels | Only a literal 7 or 8 immediately before “points” decides. Test the dotted threshold with all retained stars in the denominator and non-dark dotted stars in the numerator. Then remove dark stars. |
| Shared loci | Match complete paragraph-line IDs. Missing lines contribute no words. Keep any paragraph with text left in the reading. |
| Boundaries | Split `<->`, periods, commas and whitespace. Remove `<~>` without a space. Retain the first bracket branch and remove apostrophes, brace delimiters and numeric codes. |
| Features and variance | Bigrams are character pairs with ^ and $ word boundaries. Use word totals as the denominator even for bigrams. Both comparisons use the same fixed-count permutation variance, including the page-flip test. Ignore variances at or below 1e−9. |
| Null sequence and tails | Restart Random(781) for each reading, then generate points and dots in sequence. Use file page order, all draws of each page together, and one random bit for each page flip. Reuse draws across feature sets. Count ties within 1e−9 with a plus-one correction. |

## Independent checks

I previously checked comment stability for T783. For this review I read
T781's delegated conventions and wrote a new reader and statistic without
importing or running the reviewed code. For a page of n paragraphs with
k in the chosen class, multiply each feature's sum of squared centered
residuals by k(n−k)/(n(n−1)). Sum these contributions over pages. Pages
with a single class contribute zero. The dot test uses whole-page flips
to estimate its tail even though it uses the fixed-count variance to
weight features.

[Plan](plan.md) and [synthetic checks](toy.csv) were committed at
`b28b0b9b` before real counts. Exhaustive placements give the predicted
toy statistics. On the planted example two of 256 page flips reach the
observed statistic. Removing centering fails the page-sum check. All
CSV files replayed byte for byte.

From the worktree root set `DATA` to the directory containing `ivtff/`.

```sh
nice -n 10 python3 -I -B scripts/t1064_recount.py --toy
nice -n 10 python3 -I -B scripts/t1064_recount.py
nice -n 10 python3 -I -B scripts/t1064_recount.py --verify
```

The negative check must exit with status 1.

```sh
nice -n 10 python3 -I -B scripts/t1064_recount.py --mutate
```
