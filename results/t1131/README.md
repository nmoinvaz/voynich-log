# T1131 · Does ten stand out once we account for groups of five?

**Exploratory, undecided.** The eight groups of ten exceed the conditional
expectation of 5.8. The exact chance of eight or more under this model is
6004/84375, about 7.12%. This misses the .05 rule. There is no power
guarantee, so the result cannot exclude a preference for ten.

| Quantity | ZL3b | IT2a |
|---|---:|---:|
| Zodiac pages | 12 | 12 |
| Groups divisible by five | 15 | 15 |
| Observed tens | 8 | 8 |
| Tens forced by the margins | 4 | 4 |
| Observed additional tens | 4 | 4 |
| Expected additional tens | 1.8 | 1.8 |
| Exact upper tail | .07115852 | .07115852 |

Both readings give identical group sizes on these pages. Their agreement
checks the transcription grouping. They are not independent observations.

## Why the probability changes

[T1125](../t1125/README.md) used T482's full zodiac and cosmological frame.
It fixed the label total and group count per page. It left the number of
groups divisible by five free. Under that rule, eight tens were very
unusual. F561 stands.

This comparison uses the [T495 zodiac subset](../t495/results.md). On each
page it also fixes how many groups are divisible by five, including tens.
The number of tens remains free wherever possible. A page with 15 labels
in two such groups can only split as 5+10 or 10+5. Four pages have those
margins. Each contributes exactly one ten under every allowed division.
Subtracting those four from both sides leaves the same tail probability.
The null treats page divisions independently, even where the scribe may
have reused a layout.

| Pages | Possible tens per page | Expected tens per page |
|---|---:|---:|
| f70v1, f71r, f71v, f72r1 | 1 | 1 |
| f70v2, f73r, f73v | 0 or 1 | 4/15 |
| f72v1 | 0 or 1 | 2/5 |
| f72r2 | 0, 1 or 2 | 3/5 |
| f72r3, f72v2, f72v3 | 0 | 0 |

Only five pages contribute any variation. The test addresses the *count*
of tens. It does not test whether 10+5 is preferred over 5+10. It does not
establish what the labels mean or why the sizes were chosen.

## Calculation and implementation details

[Pages](pages.csv) gives each page's ordered sizes, number of allowed
compositions, minimum and maximum, expected count and inclusive upper tail.
[Distribution](distribution.csv) gives all possible totals and probabilities.
[Scores](scores.csv) gives the exact fractions.

| Step | Convention |
|---|---|
| Parsing | ZL header I=Z in both readings. Same numeric L locator grammar and run boundaries as T1125. Count every admitted L regardless of its contents. |
| Multiples of five | Count all positive parts divisible by five. Fix their number on each page, leaving their positions free. |
| Counting | Append each possible first part and recurse on remaining labels, parts and required multiples. Count ordered compositions equally. |
| Combining | Multiply counts across pages and sum over ways to reach each total. Keep forced contributions. Count ties in the upper tail. |

The pre-score [checks](checks.csv) and [plan](plan.md) were committed as
3aef7618. Exhaustive enumeration through 15 labels and the planted
nonforced example passed. Changing the required number of multiples breaks
the forced-ten toy. All tables matched on replay.

## Replay

From the worktree root, with inputs `$DATA/ivtff/ZL3b-n.txt` and
`$DATA/ivtff/IT2a-n.txt`, run

```sh
export DATA=/Users/nathan/Source/voynich-log/dl
nice -n 10 python3 -I -B scripts/t1131_recount.py --gate --verify
nice -n 10 python3 -I -B scripts/t1131_recount.py --verify
nice -n 10 python3 -I -B scripts/t1131_recount.py --mutate
```

Omit both verification flags to regenerate. The mutation must exit 1.
