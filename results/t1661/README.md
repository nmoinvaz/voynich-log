# T1661 · Position drift under three-reader agreement

**Supported under #1264.** The rightward shift persists when all
three transcriptions give the same word. Removing the disputed slots
leaves 104.1% of the shift measured on all aligned IT2a twins.
Disagreements alone cannot account for the measured shift on these
lines. This test cannot separate marks on the page from reading
choices shared by all three transcriptions.

## Decision

| Quantity | Observed | Required for support |
|---|---:|---:|
| Shift forecast, +.035 | 9991/10000 | at least 97% |
| Planted control, +.035 | 20/20 | at least 18/20 |
| Agreed D, upper-tail p | 1/10001 | below .01 |
| Agreed D divided by aligned D | 1.04099 | at least .75 |

| Family | Twin pairs | All memberships | Agreed | All D | Agreed D | Ratio |
|---|---:|---:|---:|---:|---:|---:|
| ch/sh | 18 | 1671 | 1570 | .03942 | .03694 | .9371 |
| o/qo | 23 | 2097 | 1980 | .04030 | .04530 | 1.1240 |
| t/k | 24 | 1996 | 1875 | .04476 | .04650 | 1.0389 |
| **Pooled** | **65** | **5764** | **5425** | **.04159** | **.04330** | **1.0410** |

See [score.csv](score.csv) and [per_twin.csv](per_twin.csv).
Only the pooled row on all aligned lines decides. The p-value is
at the permutation floor. It tests the agreed shift against zero.
It does not test the difference between the two overlapping samples.
The ratio above one does not establish that filtering strengthens
the effect.

## Sample and disagreement

| IT2a lines | ZL3b | GC2a | Common loci | Equal kept lengths | No dropped slots |
|---:|---:|---:|---:|---:|---:|
| 3833 | 3845 | 3840 | 3798 | 1618 | 1545 |

Of 9942 interior slots on aligned lines, 3871 hold an IT2a twin.
Three readers agree at 3645 of those slots. The other 226 give
a disagreement rate of 5.84%. A token in multiple pairs contributes
once to this rate and once per membership to D. For D each twin's
difference is weighted by the number of its tokens in the sample.
The filter preserves the original positions and full line length.

The following columns identify a sole dissenter when the other two
readers agree. A three-way split has no majority. Fifths are based
on full-line word index divided by length minus one, with first and
last words excluded from scoring.

| Fifth | Twin slots | Disagreements | Rate | IT2a | ZL3b | GC2a | Three-way |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 551 | 37 | 6.72% | 6 | 8 | 22 | 1 |
| 2 | 959 | 54 | 5.63% | 6 | 12 | 35 | 1 |
| 3 | 922 | 51 | 5.53% | 8 | 9 | 30 | 4 |
| 4 | 881 | 50 | 5.68% | 7 | 10 | 32 | 1 |
| 5 | 558 | 34 | 6.09% | 9 | 8 | 16 | 1 |

The highest rate is in the first fifth. There is no steady rise
or fall. These rates are descriptive. The table below counts
the lone reader's exact choice by twin membership. Each cell gives
first form / partner / other spelling. For example, the first
column reports ch / sh / other for the exact IT twin in question.
A dissenting IT2a token always belongs to its own reference pair.
The other readers can give spellings outside it.

| Fifth | ch/sh/other | o/qo/other | t/k/other |
|---:|---:|---:|---:|
| 1 | 2 / 3 / 15 | 1 / 0 / 13 | 2 / 1 / 9 |
| 2 | 5 / 2 / 19 | 2 / 0 / 24 | 4 / 3 / 24 |
| 3 | 4 / 3 / 16 | 2 / 1 / 18 | 4 / 1 / 20 |
| 4 | 4 / 0 / 13 | 3 / 1 / 28 | 5 / 2 / 21 |
| 5 | 1 / 1 / 9 | 3 / 3 / 14 | 4 / 8 / 10 |

[Fifths by family](fifths.csv), [forms by reader and role](forms.csv)
and [exact alternative spellings](alternatives.csv) retain the
breakdowns, including all three readers when there is no majority.

## Limits and checks on the plan

Equal word counts do not guarantee identical boundaries. An omitted
word can shift later indices. As specified, restricting to lines
with no dropped words gives the following pooled result.

| Lines | All D | Agreed D | Ratio |
|---:|---:|---:|---:|
| 1545 | .04153 | .04294 | 1.0339 |

This restriction cannot correct offsetting boundary choices. More
than half of the common loci had unequal kept lengths. The inference
is confined to the aligned sample. GC2a is rendered with a table
learned from alignments to the other readings, as noted in
[the T646 plan](../t646/plan.md). These readings share pages and
can share biases. The issue's phrase “in the ink” is stronger than
what agreement establishes. No threshold or decision changed.

## Audit and reproduction

Base 14af6c4ca43a897d966866823d3ef1f5780b1ad6. The initial plan
at d133d6d7 preceded the counts at 869de588. The forecast and
updated plan at 8300ca4a preceded the control at 1c8bee20.
The [control report](https://github.com/nmoinvaz/voynich-log/issues/1264#issuecomment-8005510456)
preceded scoring. The positive control produced mean D .03620.
Its expected shift was .035. Sorted line contents were used for both
gates. The independent coefficient calculation was checked against
T1607's underlying statistic for every score.

Use the normalized files in DATA/ivtff and the committed GC mapping.
The counts script checks their digests on every load. RUN means the
3.14 interpreter with flags `-I -B`, one worker at niceness 10.
Set OUT to results/t1661 and use a fresh subdirectory there for the
second run. The script abbreviations below are relative to scripts/.

| Name | File |
|---|---|
| C | t1661_counts.py |
| N | t1661_null.py |
| S | t1661_score.py |

| Command | Exit |
|---|---:|
| RUN C, N and S individually with --verify | 0 each |
| RUN C, N and S individually with --mutate | 1 each, expected |
| RUN C DATA OUT | 0 twice |
| RUN N DATA OUT forecast | 0 twice |
| RUN N DATA OUT control | 0 twice |
| RUN S DATA OUT | 0 twice |
| Byte comparison of all generated CSV files | 0 for each of 12 |

The full repeat was byte-identical. Fixtures check index alignment,
overlapping memberships, exact permutation variance and expected
plant size, fifth boundaries and the verdict rule. Traversal uses
input order, sorted keys or fixed family lists. Unordered membership
tests do not affect results. The conditional hash sweep does not apply.
