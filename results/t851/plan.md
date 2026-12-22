# T851 · Do ZL ligature marks concentrate on particular pages?

[Issue 454](https://github.com/nmoinvaz/voynich-log/issues/454) at 14b5ce4f.
Use T167's raw_lines and headers unchanged. Retain readable P tokens
including brace letters and use the original mark flag. Use ? for missing
hand or illustration type. Reproduce every published hand and section
denominator and percentage to two decimals before any page mark total.

Group occurrences by exact cleaned word, hand H and illustration type I.
Only groups on at least two pages with both flag values are mobile.
Report exclusions by one page first, then constant flags. Freeze stratum
totals and the page of each occurrence without its flag. The statistic
counts unordered pairs of distinct marked mobile tokens on the same page,
including pairs from different mobile strata. Exchange flags within each
stratum preserving its marked count. Include ties in the upper tail and
add one to numerator and denominator. Supported at p ≤ .05, refuted at the
gated strength otherwise. This tests transcriber annotations. It cannot
establish how the marks arose.

## Controls before any observed page totals

Use only stratum margins and token locations. Each synthetic negative
assigns marks uniformly without replacement. In each plant choose a fresh
fifth of the distinct mobile pages per H and I combination, rounding up.
Share favored pages across words. Sample the fixed number of marks in each
stratum successively without replacement using the weights below.
Rank independent exponential waiting times divided by weights to implement
this draw. Use independent uniform assignments for the exchange null.

| Setting | Value |
|---|---:|
| Favored page weight | 8 |
| Other page weight | 1 |
| Trials per arm | 100 |
| Permutations per trial | 999 |
| Minimum planted calls | 80 |
| Maximum negative calls | 10 |
| Final permutations | 9,999 |

Use NumPy PCG64 seeded with [851, arm, trial, purpose]. Arms from zero are
negative, planted, observed. Trial numbers start at one with zero for the
observed sample. Purpose zero assigns flags and one generates permutations.
Sort stratum and page keys. Verify an exhaustive overlapping toy, margin
preservation, self-identity, tie handling and an intentional failure.
Commit the reproduction and gate before scoring. A failed gate means
untestable. Require byte-identical replay.
