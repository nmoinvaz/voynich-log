# T653 · The three readings agree slightly more often at line starts

Line openings meet the registered **as reliable** rule on the retained
lines. Agreement on the first glyph was 1.15 percentage points higher at
the margin. The 95% interval from resampling pages stays within the
three-point tolerance and above zero.

| Section | Lines used / ZL lines | First word | Later words | Gap in points | 95% interval |
|---|---:|---:|---:|---:|---:|
| A | 808 / 1,557 | 99.26% | 97.99% | +1.27 | +0.57 to +1.93 |
| B | 1,068 / 2,467 | 98.69% | 97.68% | +1.01 | +0.05 to +1.96 |
| Pooled | 1,876 / 4,024 | 98.93% | 97.79% | +1.15 | +0.47 to +1.77 |

[Plan](plan.md) · [Position coverage, counts, controls and shares](tables.md) · [GC conversion](../t442/sources.md)

## What this comparison covers

Only 46.62% of the ZL lines qualified. The largest exclusion was unequal
word counts across ZL, IT2a and GC2a. Those lines may be harder to read.
Matching word counts also cannot guarantee identical word boundaries.
Unreadable words keep their positions and never become comparisons. A
tested line must have a readable opening and at least one comparable later
word. Each comparable word contributes once. The interval comes from 2,000
draws of whole pages with replacement. It measures page variation under this
selection and cannot measure shared editorial errors. T442 learned GC's
conversion from ZL and IT2a.

## Opening preferences

On later paragraph lines where all three readings agreed on the opening,
all six tested shares were within 20% of T632. For each initial the share
counts the fraction of ZL words with that initial that open a line.

| Section | Initial | T632 | Matched lines | Matched and unanimous | Unanimous without count filter |
|---|---|---:|---:|---:|---:|
| A | y | 37.07% | 41.55% | 41.34% | 37.39% |
| A | t | 31.10% | 33.88% | 34.17% | 31.85% |
| A | ch | 4.19% | 4.46% | 4.38% | 3.64% |
| B | y | 41.35% | 38.17% | 37.98% | 41.53% |
| B | t | 33.91% | 40.00% | 40.23% | 34.42% |
| B | ch | 1.99% | 2.12% | 2.13% | 1.93% |

The largest relative change was +18.65% for t in B. Most of that increase
was already present before requiring agreement on the opening. Removing
the equal-count and later-word restrictions brings that share near T632.

## Checks and reproduction

A reader cross-check first stopped at f34r.4. On six ZL lines the T442
alignment reader splits at `<~>`, while T632 strips the tag. Reconstructing
the joined form accounted for every mismatch. The primary alignment keeps
T442's rule. The secondary shares use the original T632 reader and reproduce
the six published denominators and opening counts.

ZL agreed perfectly with itself. Every planted margin change and every
all-position control met its criterion. A second run matched byte for byte.
From this worktree with NumPy, the T442 cache and standard checkouts, run

```sh
nice -n 10 python3 -I -B scripts/t653_agreement.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t653/tables.md -
```

Use `--mutate=position`, `--mutate=self` or `--mutate=plant` before the pipe
to reproduce the three deliberate failures.
