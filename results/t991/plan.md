# T991 plan

An independent recount of T979. The rule is the one filed on issue #594. This file is committed
before any check. Python 3.10 standard library, one process at below-normal priority.

## Sources

`results/t979/plan.md`, `README.md`, the rule on #582 and its clarifying comments. The reviewed
script is not read before the first pass is committed. It is never imported.

## Targets

| Quantity | ZL3b | IT2a |
|---|---:|---:|
| strata | 406 | 398 |
| lines | 1,870 | 1,869 |
| words in top lines | 8,749 | 8,507 |
| one-off words in top lines, T | 1,001 | 957 |
| E[T] | 965.7 | 937.5 |
| R = T / E[T] | 1.037 | 1.021 |
| p, two-sided exact | .083 | .333 |

The README's `sd / E` (2.08%, 2.09%) and lower bounds (.996, .980) are checked too. They do not
enter the verdict. The gate, controls and "beside" rows are not recounted.

## Verdict

* supported: strata, lines and counts match exactly, and E, R and p match to the decimals shown
  (E to 1, R and p to 3). `score.json` is opened after the first pass to compare E, R and p at
  full precision.
* refuted: one of them fails under the reviewed code's convention, with a concrete case.
* undecided: a check cannot run.

## Reading, as the plan states it

* Pages with `$L=A` or `$L=B`, loci of any P type, titles included.
* `<->`, `<~>` and commas split words. The first alternate reading is taken. Braces and
  apostrophes are removed and their letters kept. `@nnn;` stays in the word.
* A line with no words is not a line. A line holding `<%>` opens a paragraph.
* A type is the exact cleaned string, counted over all P lines, opening lines included. A word
  with `?` counts toward its line's length, never as one-off.
* Per page, the top half is the first `floor(n/2)` non-opening lines and the bottom half the last
  `floor(n/2)`.
* A stratum is a page and a word count.

## Steps the plan leaves open, first-pass choice

| Step | First-pass choice |
|---|---|
| word separator | `.` as well as `,`, `<->`, `<~>` |
| other `<...>` tags and `<!...>` comments | deleted without a split |
| alternate reading | `[a:b]` gives `a`, before braces are removed |
| case | kept |
| locus type | the letter after the position symbol in `<page.n,@Px>` |
| "one-off counts differ" | the stratum's lines do not all hold the same number |
| lines, words in top lines | summed over counting strata only |
| null | in each stratum, any set of as many lines as are on top is equally likely |

After the first pass, `scripts/t979_run.py` is read. Where it differs on a step the plan leaves
open, its convention is taken, the recount is run again, and both results are recorded.

## Exactness

The null is a convolution of integer subset counts. E, the variance, R and p are `Fraction`s, and
rounding happens only for display. Checks: the DP against brute force on small strata, and its
mean and variance against the closed forms.
