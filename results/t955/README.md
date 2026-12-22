# T955 · Does an independent recount reproduce T937's circular-text endings?

**Supported.** Rebuilt from the #540 rule, T937's README and plan, every decisive number matches in both
readings: loci, pages, variable loci, words, X, E, upper p, cut, exact size and power at 4 times the odds.
Coverage counts, the shared subset, the margins hash and the binomial miss chances also match. The sampled
gate calls match only under T937's draw-weight scale, which the plan did not state (see below).

[Plan](plan.md) · [checks](checks.csv) · [score](score.csv) · [loci](loci.csv) · [unstated sweep](unstated.csv)

| Quantity | ZL3b-n T937 | ZL3b-n recount | IT2a-n T937 | IT2a-n recount |
|---|---:|---:|---:|---:|
| Loci / pages / variable | 40 / 23 / 36 | 40 / 23 / 36 | 49 / 24 / 43 | 49 / 24 / 43 |
| Words | 1050 | 1050 | 1281 | 1281 |
| X | 6 | 6 | 7 | 7 |
| E | 5.97 | 5.97 | 6.54 | 6.54 |
| Upper p | .5669 | .5669 (.566934) | .4883 | .4883 (.488309) |
| Cut | 11 | 11 | 11 | 11 |
| Exact size | .02470 | .02470 | .04841 | .04841 |
| Power at 4× | .95373 | .95373 | .98487 | .98487 |
| Cc records / under five / nonplain | 72 / 1 / 31 | 72 / 1 / 31 | 72 / 1 / 22 | 72 / 1 / 22 |
| Shared 34: short last, E | 4, 5.15 | 4, 5.15 | 5, 4.56 | 5, 4.56 |
| Margins SHA256 | match | match | match | match |

Neither reading reaches p .05, so T937's refuted call stands. The one short first word is f57v.2 in both. In
ZL f70r2 holds two of the six short endings; IT's seven fall on seven pages. The miss chance at threefold odds
is 32.8% for ZL and about 0 for IT; at fourfold both are below .0001%.

## What was run

`python3 -I -B scripts/t955_recount.py DATA OUT` and `scripts/t955_unstated.sh DATA OUT`, Python 3.10, one
below-normal process. The recount takes seconds; the sweep a few minutes. Two runs gave byte-identical
loci.csv, score.csv, checks.csv and unstated.csv. T937's and T442's code was opened only after the recount.

- Exact integer products of (n−k + k·x) give the null and the 4× and 3× laws; every comparison with .05 and
  .80 is a Fraction comparison.
- The rotation law matches an exhaustive joint enumeration over all pairs of toy circles of up to 4 tokens
  (ties and constant lists included). Counting the first token instead of the last differs from the
  last-token count on 14 of 30 toy lists.

## Failing checks

Four checks fail under the plan's default, all non-decisive: sampled calls ZL 6 null and 192 plant (T937: 5
and 186), IT 11 and 195 (T937: 6 and 197). The cause is the integer scale of the draw weights, not the law.
T937's gate (`scripts/t937_gate.py:139`, weights from `t862_gate.distribution`) uses C(n−1, k) for a short
last token's absence and C(n−1, k−1) for its presence, per locus, where I used (n−k) and k. The two are
proportional per locus but give different totals for `randrange`. With `--unstated=weights=hyper` all four
sampled-call checks pass and the sweep shows 0 failing checks. That convention came from reading T937's code
after the recount, so it is fitted, not independent. The null and plant laws, the cut, size and power do not
depend on it.

## Unstated steps

The default is what the plan fixed before counting. Effect is the change when only that step changes
([unstated.csv](unstated.csv)).

| Step | Default | Alternative and effect | T937 code |
|---|---|---|---|
| Numeric folio | `f` digits [rv] optional digit | No digit suffix: ZL 11 loci, IT 15, X 1. Every folio but fRos: no change | not opened (T442's scope) |
| Locus kind | type C, subtype c | All type C: no change | Cc |
| Comments | removed | Kept: every locus nonplain, no cut exists | removed |
| Alternatives | first | Second: ZL 35 loci, X 4 | first |
| Braces | contents kept | Contents dropped: ZL 45 loci, X 7 | kept |
| Other angle tags | left in token | Stripped: no change | not checked |
| Empty tokens | dropped | Kept: no change | not checked |
| Whitespace after the locus code | stripped | not varied; unstripped, every locus is nonplain | stripped by the loader |
| Glyph scan | cth ckh cph cfh ch sh, else one letter | Letters only: ZL p .4232, IT p .3034 | atomic (T409 G) |
| Short | at most 2 glyphs | Under 2: X 1 in both | at most 2 |
| Final word | last token | First token: X 1, p .9988 and .9993 | last |
| Hash input | list repr, page str, locus int | Tuple repr or str locus: differ | `repr` of the sorted list |
| Draw and call | `randrange`, X ≥ cut | `randint`: no change; float or strict call: sampled calls differ; law and hash unaffected | `randrange`, `x >= cut` |
| Draw weight scale | rotation counts (n−k, k) | T937 scale C(n−1, k), C(n−1, k−1): all sampled calls match (fitted) | C(n−1, k) scale |

Conventions that decide the decisive numbers: the numeric folio digit suffix, comment removal, first
alternative, braces kept, plain-token rule, atomic benches, short at most 2, last token. Each is stated in
the #540 rule or T937's plan; none was fitted. The hash form and the draw-weight scale are fixed by
T937's reported digests and call counts, so those matches check T937's code reading, not independent.

## Disagreements with the text

None in the decisive numbers. The README says the simulations used hypergeometric weights; that is what
reproduces the sampled calls, and it is a different integer scale from the rotation counts the rule names.
