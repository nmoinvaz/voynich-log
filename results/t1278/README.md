# T1278: independent recount of T380 (line-break reset without positional forms)

Verdict: **supported.** Every deciding value matches under the reviewed code's conventions.

Rule (plan.md): counts exact; z within 3 SE200 + 0.05 of my 4000-permutation z; in-line 5th percentile and
median within 3 SE100 x sqrt(4/3) + 0.05 of my 300-sample value. Deciding rows are listed in plan.md.

## Result

| Check | Count | Result |
|---|---:|---|
| Controls (planted junction, null, in-line median >= 4), ZL3b and IT2a, all and unmarked | 4 variants | all pass (controls.csv) |
| Table cells compared (24 Voynich rows x n, z, 5th pct, median) | 97 with the verdict rule | 96 match, 1 fail |
| Deciding cells (21 incl. verdict rule) | 21 | 21 match |
| Failing cell, not deciding | 1 | IT2a A, all pairs, line break, z: T380 -0.7, mine -0.95 (tolerance .25, off by .252), `results/t380/t380_IT2a-n.md:15` |

Deciding values (mine / T380):

| Row | n | z | in-line 5th pct | in-line median |
|---|---:|---:|---:|---:|
| ZL A+B all line break | 3311 / 3311 | -1.38 / -1.5 | 36.1 / 35.8 | 41.2 / 41.3 |
| ZL A+B unmarked line break | 1302 / 1302 | -1.22 / -1.2 | 16.7 / 16.9 | 20.9 / 20.6 |
| ZL A+B unmarked plant stem | 419 / 419 | 0.60 / 0.5 | 4.0 / 4.2 | 6.2 / 6.4 |
| ZL A unmarked line break | 614 / 614 | 0.68 / 0.6 | | |
| ZL B unmarked line break | 688 / 688 | -1.06 / -1.1 | | |
| IT2a A+B unmarked line break | 1281 / 1281 | -0.95 / -0.9 | 15.6 / 15.4 | 18.8 / 18.0 |

T380's verdict rule applied to my ZL A+B unmarked numbers (median 20.9 >= 4, z -1.22 < 2): refuted (the reset is the pen's), as T380 says.
The one failing cell is a single 200-permutation draw sitting at 3.0 SE (plus rounding) among 96 comparisons,
and it is an all-pairs A row that decides nothing.
This verdict depends on Monte Carlo draws (z, percentiles) and on the conventions below. Counts are exact.

## Unstated steps (plan defects, not failing checks)

My first-pass counts (blind_counts.csv, built before reading T380's code) were off by -4 to +4 in 13 of 24 count cells
(plan.md's addendum says 14; 13 is right). Under the reviewed code's conventions all 24 count cells match exactly.

| Step the plan leaves unstated | Reviewed code's convention (used) | My blind first pass |
|---|---|---|
| Word with `?`, `@NNN;`, apostrophe or digit | word dropped from its line; neighbors become adjacent | pair dropped (or word kept) |
| `[x:y]`, `{..}`, other tags, `<~>` | x kept; braces removed, content kept; tags deleted (`<~>` too) | similar |
| Comma | a space | space (join gave the same IT2a numbers) |
| Paragraph start | `<%>` or locus `@`; end `<$>` | same, plus other loci |
| Glyph units | cth ckh cph cfh ch sh single | same |
| Null for z | right glyph permuted within (page, right word last in line) | page only (plan.md) |
| Size matching | per (page, right-last flag) counts, same-stratum draws, with replacement when short | uniform draw from the page pool |
| In-line pool | pairs inside a line, not across a gap, on the pages of the row, same filter | same |
| Percentile | sorted(v)[int(q n)], so the 5th of 100 is the 6th smallest | linear interpolation |
| z denominator | population SD of 200 null draws | not stated |
| Drawing gaps | `<->` only; `<~>` ignored | `<~>` option |
| fRos and non-A/B pages | pages without `$L=A` or `B` drop | same |

Not run: the stratified null and size matching were not swapped for my blind versions, so how far the
percentiles move under those choices is untested. The Latin pour rows (controls with M planted) were not rebuilt:
the plan gives no pour recipe. T380's IT2a "control-failed" verdict rests on those rows and is not checked here.

## Files

- plan.md (fixed before any count; addendum after reading the code), stage_log.md (sha256 of plan, blind counts and scripts)
- blind_counts.csv (first pass), controls.csv, run1/my_rows.csv, checks.csv (97 checks, location as file:line)
- scripts/t1278_parse.py, t1278_counts.py (first pass); t1278_recount.py, t1278_compare.py (stage 2)
- Reproduce: `python3 -I -B scripts/t1278_recount.py controls|rows dl/ivtff OUT` then `t1278_compare.py results/t380 OUT results/t1278`.
  Two runs of rows and controls gave byte-identical my_rows.csv, controls.csv and checks.csv (run1 kept, run2 matched).
