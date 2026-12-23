# T1075 · Recount the pooled ring-start gate

[Issue 678](https://github.com/nmoinvaz/voynich-log/issues/678) ·
[T766 plan](../t766/plan.md) · [Published gate](../t766/t766.md)

T766 and T737 were other runners' work. My generic inventories for
T793, T794, T807, T809 and T883 list T766. I also worked on T685
and on similar loci in T1050. I read the published gate table before
proposing this check. After filing I inspected T766 and T726 for
conventions missing from the plan. No reviewed imports. Write a fresh
reader and page resampler, using the earlier independent standard-library
PCG64 stream for the published default_rng sequence.

| Reading | Ring pages | Ring units | Later words on those pages | All line starts | Plant | Low | High | Raised / 20 | Plain / 20 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 28 | 209 | 2,584 | 3,343 | 1.26 | 1.13 | 1.40 | 4 | 0 |
| IT2a | 28 | 212 | 2,556 | 3,330 | 1.25 | 1.12 | 1.39 | 5 | 0 |

Supported on exact counts, plant odds and endpoints within .005 and
both cells below 16 detections. Refuted on any miss. Undecided if a
check cannot run. T766 stays undecided. No observed ring share,
individual glyph test, label comparison or post hoc analysis.

## Before real data

Commit the plan, toy script and output. Require exact continuation and
ring counts, rejection of an unreadable first token, exclusion of labels,
a known pooled odds ratio and a broken-frame mutation. Changing a
readable ring opener to another readable opener must leave the entire
input to the gate unchanged.

## Method

Only record whether the first token of a ring or circle is readable.
Keep continuation loci. For P loci count readable starts unless marked
as a paragraph start. Compare those starts to later readable tokens of
P, R and C on pages with both kinds. Use the union of y, t and ch.

Stratify by page. Compute Mantel–Haenszel odds and a percentile interval
from 2,000 page draws with replacement. Simulate ring successes by
multiplying each ring page's later-word odds by one for 20 copies,
then by the pooled line-start odds for 20 more. Restart Random(766)
per reading for Bernoulli draws. Use separate PCG64 streams seeded
766 for the line interval and for all successive synthetic intervals.
Count calls on the side of the plant when the interval excludes one.
Replay each CSV by byte comparison.
