# T1393 plan: recount of T197 (F200)

Written before any count. Solver commit: 73d38a1c (not used by this recount).

## Sources read before the blind push

The T197 section of results/t193_200.md, tasks.csv row T198, finding F200 and issue #996.
Data: ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt, sha256
bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc.

## Counts

1. Label words and their share starting with o, with a 95% token bootstrap range.
2. Paragraph words and their share starting with o, with a 95% token bootstrap range.
3. The ratio of the two shares, and whether the ranges overlap.

## Parse (my reading; the report section states none of it)

1. Locus lines are `<page.number,XTt> text`. The type letter T is the one after the locator
   character X. Labels are T = L (every subtype). Paragraph text is T = P. C and R loci are unused.
2. Remove inline comments `<!...>`, and the `<%>` and `<$>` marks.
3. `<->` and `<~>` end a word.
4. `[a:b]` takes the first reading.
5. `{...}` keeps its letters and drops the braces.
6. `@NNN;` counts as one glyph, not o. Apostrophes are dropped.
7. `.` and `,` both separate words.
8. Every non-empty token is a word, including tokens with `?`. A word starts with o if its first
   character is o (lower case only).

Variants, reported beside the primary and never deciding: `{...}` letters deleted; `,` joining;
`<->` joining; words with `?` dropped; last reading of `[a:b]`; C and R loci added to the text.

## Bootstrap

Resampling n tokens with replacement gives a Binomial(n, p) count of o-words, so each draw is
random.Random(seed).binomialvariate(n, p) / n. 10,000 draws, seed 1393 for labels and 13930 for
text. The bounds are sorted[int(0.025 N)] and sorted[int(0.975 N)].

## Tolerances

| Value | T197 | Tolerance | Decides |
|---|---:|---|---|
| Label words | 1,010 | exact | yes |
| Paragraph words | 34,737 | exact | yes |
| Label share | 52.5% | exact to the printed digit | yes |
| Text share | 20.6% | exact to the printed digit | yes |
| Label bounds | 49.5, 55.4 | tol below | yes |
| Text bounds | 20.2, 21.0 | tol below | yes |
| Ratio "two and a half times" | 2.5 | own ratio in [2.25, 2.75) | yes |
| Call "supported" | ranges disjoint | own ranges disjoint | yes |

Bound tolerance, in percentage points: 4 sqrt(SE_target^2 + SE_own^2) + 0.05.
SE_own is the Monte Carlo SE of a 2.5% or 97.5% quantile in the normal approximation:
100 sqrt(p(1-p)/n) sqrt(0.025 x 0.975 / N) / phi(1.96) = 267.1 sqrt(p(1-p)/n) / sqrt(N),
with N = 10,000 and p, n from my count. SE_target = SE_own sqrt(N / N_target). The report gives no
draw count, so N_target is the one in T197's code, read after the blind push.

## Verdict

supported if every deciding value matches and the call follows. refuted if one fails under the
reviewed code's convention, with a concrete case. undecided if a check cannot run. If the values
reproduce only under the loader as it ran when T197 was logged, judge under that loader and report
the committed loader's values beside them.
