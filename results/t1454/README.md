# T1454: T671's line-drift call on equal samples

**Verdict: the call does not hold.** With all three streams cut to their first 12,000 tokens, the
Voynich's line overlap (1.42) is nearer the gazetteer's (1.57) than Macer's (1.18). By the frozen
rule T671's T3 call fails. The exploratory windows point the other way: the first cut is the only one
of 20 that fails.

## Deciding numbers

N = 12,000 (stream lengths: Voynich 34,820, Macer 13,967, gazetteer 14,409).

| Text | Overlap ratio, first 12,000 | Full stream (T671) |
|---|---:|---:|
| Voynich | 1.4218 | 1.2232 |
| Macer | 1.1756 | 1.1842 |
| Gazetteer | 1.5721 | 1.5708 |

| Distance from the Voynich | First 12,000 | Full stream |
|---|---:|---:|
| to Macer | 0.2462 | 0.0390 |
| to the gazetteer | 0.1503 | 0.3475 |

The difference, .096, is well outside the .01 tie band. Only the Voynich's cut moves the call: the
two controls change by .009 or less.

This touches the line-drift part of F749 only. T1 and T2 were not rerun.

## Exploratory: 20 windows of 12,000 tokens

These do not change the call.

| Call | Windows | All 8,000 combinations of windows |
|---|---:|---:|
| holds (nearer Macer) | 95% | 95% |
| fails (nearer the gazetteer) | 5% | 5% |
| undecided | 0% | 0% |

| Text | Lowest ratio | Highest ratio |
|---|---:|---:|
| Voynich | 1.139 | 1.422 |
| Macer | 1.136 | 1.207 |
| Gazetteer | 1.558 | 1.588 |

- The one failing window is window 0, which is the judged cut. It also has the Voynich's highest
  ratio.
- Window 1 starts 1,201 tokens later and gives the Voynich 1.216.
- The windows overlap heavily, so they are not 20 independent samples. The Macer and gazetteer
  windows are nearly the same text each time.

## Unstated steps

Each row changes one choice and leaves the rest. None of the first five changes the call.

| Choice | Voynich | Macer | Gazetteer | Call |
|---|---:|---:|---:|---|
| Adopted: the line at the limit is truncated | 1.4218 | 1.1756 | 1.5721 | fails |
| That line left out | 1.4218 | 1.1758 | 1.5724 | fails |
| That line kept whole | 1.4218 | 1.1756 | 1.5725 | fails |
| Whole pages only | 1.4280 | 1.1752 | 1.5724 | fails |
| Ratios rounded to 2 decimals before judging | 1.42 | 1.18 | 1.57 | fails |
| Distance as absolute log ratio | 1.4218 | 1.1756 | 1.5721 | fails |

The reader is fixed by the rule. These departures from it show what the Voynich value rests on.

| Voynich reader change | Voynich | Call |
|---|---:|---|
| `{...}` letters kept | 1.4131 | fails |
| `<~>` breaks words | 1.4199 | fails |
| Unreadable words kept | 1.4203 | fails |
| All pages, not only `f<n>r/v` | 1.4218 | fails |
| All loci, not only paragraphs | 1.6889 | fails |
| `,` joins words | 1.2744 | holds |

Reading `,` as no break reverses the call. The committed reader splits there.

## Checks

[checks.csv](checks.csv) has 8 rows. The one failing row is the frozen rule itself
(`findings.csv:750`, F749).

- The full streams give the committed overlaps in `coords_result.md`.
- The first 12,000 Voynich tokens give T1444's 1.42.
- A second reader and overlap routine, from my T1444 recount, gives the same three ratios on the cut
  to 10 decimals.

## Conflict in the issue

The rule says to use `coords.py`'s measure and the committed reader. The runner paragraph says not to
import the reviewed task's scripts. The rule and the coordinator's message were followed, and the
second routine above covers the Voynich without that import.

## Run

[plan.md](plan.md) was pushed before any T1454 count (597297d1). The Voynich and full-stream values
were already known from T1444 and T671, as the plan says.

Python 3.10.0, standard library, one process, below-normal priority, about 5 s. Two runs are
byte-identical: [result.json](result.json), [checks.csv](checks.csv), [run.log](run.log). Data are
read from the research checkout, since `dl` does not hold Macer.

```sh
python3 -I -B scripts/t1454_equal.py <research dir> results/t1454
```
