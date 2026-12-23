# T1309 plan: recount of T432

Written before any count.

## Read so far

The issue, T432's and T1309's rows in tasks.csv, F488, results/t432/t432.md and t432b.md,
and the raw IVTFF files. t432.log and all t432 and T199 code are unopened.
The two reports already show the expected ring sizes, correlations and p values.

## What is counted

Per transcription (ZL = ZL3b-n.txt, IT2a = IT2a-n.txt), for each zodiac ring: the number of
i glyphs, e glyphs and all glyphs of each label, against its position in the ring.

## Parse steps (my first reading)

1. A locus line is `<page.n,xLz> text`. Only type Lz is used.
2. A ring starts at `@Lz` (or at the first Lz of a page) and takes every later Lz locus of that
   page up to the next `@Lz`. Other locus types in between do not end it.
3. Position is the index in locus order. Rings with fewer than 8 labels are dropped.
4. Text: drop `<...>` markup and comments; `[a:b]` takes the first reading; braces are removed
   and their letters kept; apostrophes are dropped; `.` and `,` are not glyphs.
5. Glyphs: `ch`, `sh`, `cth`, `ckh`, `cph`, `cfh` count as one each; `@nnn;` counts as one;
   `?` counts as one; every other letter counts as one. i and e counts are letter counts.
6. Spearman rho with average ranks for ties. A ring with a constant count has rho 0 and stays
   in the mean.
7. Statistic: mean |rho| over rings. Also signed mean rho and the number of rings with rho > 0.
8. p: 10,000 shuffles of the labels within each ring, one-sided, (1 + hits)/(1 + 10,000),
   random.Random with my own seed.
9. Control (ZL): in each of 10 seeds a random half of all kept labels gets
   floor(position/4) extra i's, position counted from 0. Flagged means p < .05/3 and
   mean |rho| >= .3 on the i count.

## Tolerances

| Value | Tolerance |
|---|---|
| Ring count, label count, labels per ring, rising rings, control seeds flagged | exact |
| Correlations printed to 3 decimals | equal within 0.0005 |
| Correlations printed to 2 decimals | equal within 0.005 |
| p printed to 4 decimals | abs difference <= 3 * sqrt(p(1-p)/10000), p from my draws |
| p printed to 2 decimals (F488) | the same plus 0.005 |

## Deciding rows

* Ring count, label count and labels per ring, both transcriptions.
* Mean |rho|, signed mean rho and p for the three counts in both transcriptions.
* Control: seeds flagged, and whether it passes (at least 9 of 10).
* The verdict under T432's rule.
* F488: the same figures where it repeats them, 15 of 20 rising, and the per-ring rho range.
* The per-ring rho list in t432b.md (locus order, ZL).

Not deciding: per-seed control values (they depend on which half is drawn), the dropped-label
checks and the other label kinds (exploratory in T432). The clock-angle figures are out of
scope and are not recounted.

## Decision rule

Supported if every deciding value matches under the reviewed code's convention for each
unstated step. Refuted if one fails under that reading, with a concrete case. Undecided if a
check cannot run. A failure caused by a tolerance that proves too tight is still a failure.
