# T654 · Openings agree more often than last-word initials

On the lines T653 excluded, the three readings agree on the first word's
initial in 98.32% of cases with readable ends. Agreement falls to 77.48%
on the **initial of the last word**. The registered verdict is **undecided**.
The positive gap lies well outside the equivalence band and runs opposite
to the hypothesized shortage at the opening.

| Excluded lines | Readable ends | First word | Last word | Gap in points | 95% interval |
|---|---:|---:|---:|---:|---:|
| A | 633 | 98.10% | 74.25% | +23.855 | +20.185 to +27.565 |
| B | 1,272 | 98.43% | 79.09% | +19.340 | +16.781 to +21.973 |
| Pooled | 1,905 | 98.32% | 77.48% | +20.840 | +18.716 to +23.029 |

[Plan](plan.md) · [Counts, intervals and controls](tables.md) · [Equal-count comparison](../t653/README.md)

The start of the last word can shift when the readings place the last
space differently, even when the final glyphs agree. Word segmentation
therefore remains a possible source of the gap. This comparison cannot
measure how well the readers see the final glyph or establish which
reading is correct.

## Coverage and sensitivity

All three readings have a readable original opening on 3,902 of 4,024
ZL lines (96.97%). The main analysis can use 1,905 of the 2,148 lines
outside T653. Twenty of these have a single word in at least one reading.
Keeping only unequal counts with two or more words in every reading gives
a similar gap of +20.96 points. On the 1,782 T653-included lines with
readable ends, the first-minus-last gap is +0.90 points, the same sign as
the earlier comparison against all later words.

All six later-line opening shares on unanimous openings without a count
restriction reproduce T653 and stay within 20% of T632. The 95% intervals
are percentile intervals from 2,000 whole-page bootstrap draws. They do
not cover errors shared by all readers or uncertainty from omitted lines.

## Checks and reproduction

ZL self-agreement was perfect. The line-first and all-word controls passed
every trial. A fresh process returned identical tables. This study imports
T653's readers and bootstrap and retains its treatment of the six gap marks.

From the worktree with NumPy and the T442 cache, run

```sh
nice -n 10 python3 -I -B scripts/t654_endpoints.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t654/tables.md -
```

Use `--mutate=left`, `--mutate=self`, `--mutate=plant` or `--mutate=sign`
on the Python command alone to reproduce the four deliberate failures.
