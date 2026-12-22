# T680 · Is the last gap marked uncertain more often?

**Undecided.** GC2a has more uncertain last gaps than expected after
shuffling marks within lines and left-glyph classes. Its odds ratio
of 1.335 falls short of the [registered](plan.md) minimum of 1.5
despite an upper-tail p of .000100. The increase is larger in B.
Only the pooled GC2a last gap on continuing lines decides. A comma
records a reader's uncertainty. Establishing physical crowding would
require measurements on the page.

![Observed and shuffled odds for continuing lines](t680.svg)

| Reading and sample | Last gap OR | Mean under shuffle | Central 95% of shuffles | Upper p |
|---|---:|---:|---:|---:|
| GC2a continuing | 1.335 | .797 | .654–.953 | .000100 |
| GC2a continuing A | 1.082 | .815 | .585–1.084 | .031697 |
| GC2a continuing B | 1.550 | .835 | .642–1.037 | .000100 |
| GC2a paragraph ends | 1.331 | .998 | .739–1.296 | .015898 |
| ZL3b continuing | 2.324 | .999 | .851–1.160 | .000100 |
| ZL3b paragraph ends | 1.347 | .948 | .684–1.256 | .008799 |

One gap earlier on continuing lines, GC2a has OR .818 (p .520448)
and ZL3b .961 (p .514949). The [full tables](tables.md) include
both positions, languages, paragraph ends, every contingency table
and all control trials. The shuffle intervals show variation under
the null. They are not confidence intervals for the observed odds.

## What counted

Use [T667's](../t667/README.md) filtered lines. Require at least four
readable retained words. Use the original period or comma immediately
between readable words. Do not bridge a missing token or a drawing.
A line without an eligible target still contributes its other eligible
gaps. Classify the glyph on the left as o, a closer (y n r l m s g)
or other. Use GC2a's native marks. Its glyph mapping used ZL and IT2a.

| GC2a inventory | Count |
|---|---:|
| Text commas in the file, excluding locator punctuation | 2,459 |
| On fRos, outside the numeric-folio reader | 10 |
| All recognized separators marked uncertain | 2,449 |
| In recognized paragraph loci before filtering | 2,242 |
| On continuing lines after filtering | 1,217 |

The last gap was uncertain in 160 of 2,125 cases (7.53%) and other
gaps in 1,057 of 15,844 (6.67%). The odds ratio adjusts for left class.
The [T442a inventory](../t442/t442a_survey.md) agrees for both readings.

## Why the shuffled odds center below one

This [audit](center.md) is descriptive and was added after scoring.
The statistic pools gaps by class, while the shuffle also fixes the
number of marks in each line and class. A line contributes at most
one last gap. A group of gaps in a given class without a last gap
can contribute many marks to the comparison and none to the target.
A single gap of its class on a line keeps its own flag.

For each class, compare the expected number of marked targets using
the class-wide rate with the sum of the local rates over target lines.
All three expectations fall in GC2a. For example, in the other class
41 targets are the only gap of that class on their line. They carry
six marks against 12.79 expected at the class-wide rate. Among closers,
almost all the change comes from groups with multiple gaps.

| GC2a left class | Targets | Marked | Expected by class | Expected by line and class |
|---|---:|---:|---:|---:|
| o | 57 | 15 | 22.55 | 17.17 |
| Closer | 2,011 | 137 | 87.41 | 79.08 |
| Other | 57 | 8 | 17.78 | 10.58 |

The excess over local expectations is concentrated after closers.
Substituting the expected counts into the Mantel–Haenszel formula
gives 1.0000 under class-only exchange and .7976 under exchange within
line and class. The latter is close to the simulated mean of .7974.
The odds ratio of expected counts need not equal the mean odds ratio.

As a descriptive check let p be the marked fraction among gaps in a
target's line and class. Sum the target flags minus their respective
p values. Divide by the square root of the sum of p(1−p). There is
only one target per line and shuffles are independent across lines.
The resulting score has zero expectation and unit variance under
exchange. It does not change the decision or supply a new p-value.

| Reading | Marked | Expected | Difference | Null SD | Centered score |
|---|---:|---:|---:|---:|---:|
| GC2a | 160 | 106.8332 | +53.1668 | 8.2331 | +6.4577 |
| ZL3b | 314 | 170.2504 | +143.7496 | 10.5217 | +13.6622 |

## Checks and reproduction

The original [F452](../t418d2/t418d2.md) comparison used T418d2's gap
selection and strata of page, left glyph, right glyph and right word
length bin. Its last gap was compared to middle gaps, omitting the
first gap and the gap one earlier. The new calculation reproduced
the original adjusted OR at 2.2398. The crude OR was 1.9992.
The new study compares the target with all other readable gaps
and uses the three left classes, so its ZL estimate differs.

Under exchange the target has probability m/n of a mark in its group
of n gaps with m marks. Given the target, other counts in the class
are fixed. The script samples this exact marginal for 10,000 draws.
Upper tails include ties and add one to both counts. All 20 plants
near OR 2 met the replication rule. No unplanted sample reached p < .01.
The test checks recovery close to that specified effect.

From the worktree root with T667's input cache and NumPy, run the
commands below. The first two outputs reproduced byte for byte.
The main script also accepts `--controls` to stop before measurement.

```sh
PY=~/Source/negative-mass/.venv/bin/python3
DATA=~/Source/voynich-log/dl
REPO=~/Source/voynich-research
nice -n 10 "$PY" -I -B scripts/t680_spaces.py "$REPO" "$DATA/bible" scripts "$DATA" | diff -u results/t680/tables.md -
nice -n 10 "$PY" -I -B scripts/t680_center.py "$REPO" "$DATA/bible" scripts "$DATA" | diff -u results/t680/center.md -
nice -n 10 python3 -I -B scripts/t680_graph.py
```

Deliberate errors stopped at the intended checks. Append the option
to the Python command before the pipe.

| Script | Option | Rejected change |
|---|---|---|
| t680_spaces.py | `--mutate=context` | Collapse original ZL strata |
| t680_spaces.py | `--mutate=gap` | Bridge an unreadable word |
| t680_spaces.py | `--mutate=odds` | Wrong fixture odds |
| t680_spaces.py | `--mutate=exchange` | Omit a possible assignment |
| t680_spaces.py | `--mutate=plant` | Change the starting target count |
| t680_center.py | `--mutate=center` | Bias pooled counts |
