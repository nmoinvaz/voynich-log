# T1681: does each line lean to one twin form beyond its paragraph, with coarser strata?

**Verdict: control-failed.** The power forecast for `GC2a` (the deciding file) failed its bar: 218 of
1,000 planted copies of +-.6 log-odds rose above the null's 99th percentile, where 970 were needed. By the
plan, the scored part stops. No line of `GC2a` or `IT2a` was scored, and the positive control and the
unplanted arm were not run. The question, whether lines lean beyond their paragraph, is left open by this
design. It was not answered either way.

The coarser strata did help: 1,202 lines enter the statistic (T1673 had 65 lines in 72 cells). The design
still lacks power at +-.6, and the forecast puts the plant it could detect at about 1.25 to 1.5 log-odds.

## Deciding values

| Value | Result | Bar | Met |
|---|---:|---|---|
| `GC2a` forecast: planted copies (+-.6 per line) above the null 99th percentile | 218 of 1,000 | at least 970 | no |
| `GC2a` positive control (20 planted copies) | not run | at least 18 of 20 | stopped by the forecast |
| `GC2a` unplanted arm (20 copies, not deciding) | not run | | stopped by the forecast |
| `GC2a` lines entering the statistic | 1,202 | at least 500, else undecided | yes |
| p of the V-weighted mean line score | not computed | < .01 supported, > .05 refuted | |

| Statistic (sum of (O - E)^2 over sum of V) | `GC2a` |
|---|---:|
| Permutation null: median, 99th percentile, largest | 1.0001, 1.0546, 1.0915 |
| Planted copies at +-.6: lowest, median, highest | 0.9476, 1.0361, 1.1074 |

A plant of +-.6 per line moves the median statistic from 1.0001 to 1.0361, about two thirds of the way
to the null's 99th percentile (1.0546). The planted copies overlap the null.

## Plant size that gives 97% (from counts, not deciding)

300 planted copies per shift, seeds 16814 + k. The bar for 97% is 291 of 300.

| Shift (log-odds per line) | 0.2 | 0.4 | 0.6 | 0.8 | 1.0 | 1.25 | 1.5 | 2.0 | 2.5 | 3.0 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Copies above the null 99th percentile (of 300) | 10 | 21 | 62 | 148 | 262 | 290 | 299 | 300 | 300 | 300 |

The smallest grid shift that reaches the bar is **1.5**. The 1.25 shift gets 290, one short, so the
size lies between 1.25 and 1.5 (an odds ratio of about 3.5 to 4.5 per line, against 1.8 at +-.6). A line
would have to lean about twice as hard as the plant of the issue. The grid reading is the plan's; the
interpolation is mine.

## Why the design lacks power

Counts, from the files committed before any line was scored (`cells_GC2a.json`, `cells_IT2a.json`):

| | `GC2a` | `IT2a` |
|---|---:|---:|
| Paragraphs holding a cell | 309 | 290 |
| Lines with a twin token (paragraphs of 3 or more kept lines) | 3,230 | 3,197 |
| Twin tokens in those lines | 13,925 | 13,483 |
| Strata (paragraph x pair x twin x third) | 11,294 | 10,809 |
| Strata that can vary | 844 | 866 |
| Line-pair cells with V above 0 | 1,601 | 1,664 |
| Lines scored | 1,202 | 1,203 |
| Tokens in cells that vary (of all tokens) | 2,089 (15.0%) | 2,212 (16.4%) |
| Lag-1 pairs of scored lines | 688 | 693 |
| V summed over cells | 451.9 | 476.7 |

Only 844 of 11,294 strata (7.5%) hold both forms. A paragraph spreads its few tokens over 67 twins and
3 thirds, so most strata hold one token. In `GC2a`, 1,230 of the 1,601 cells hold a
single token in a stratum that varies, and 779 cells have `V` of exactly .25 (a lone token at `K/N` of 1/2).
For such a cell `(O - E)^2` equals `V` whatever the label is, so it cannot reveal a lean yet it adds its
`V` to the denominator. Only the 371 cells with two or more varying tokens can show a line leaning the
same way twice. The plan named this dilution (what the statistic cannot tell apart); the forecast
measured it.

## Where the task or the plan was wrong

* The issue's fixed rule keeps the statistic over all cells, as asked ("no V cutoff"). That keeps 1,202
  lines, but 77% of the cells are single-token and add noise to the denominator. The forecast measured
  this on counts alone, as it should. It is the plan working, not a bug.
* The plant of +-.6 per line was too small for these counts. The plan froze it before any count.
* No bar, stratum or cell rule was changed after seeing the forecast. The gates were not skipped.
* The paragraph rule and the 3-kept-line minimum are choices carried over from T1673. Paragraph-first
  (`*`) lines are not read by T1607's loader, so a paragraph's first line is mostly absent.
* The unplanted arm and the positive control would have checked the centering of the statistic (its
  expectation is 1). The null's median of 1.0001 is a sign that it is centered. That is not the arm.

## Recommended tasks

1. **T1681b, line lean with twins pooled inside a pair.** What: strata of paragraph x pair x third, with
   the twin's own base rate (from the file, not the paragraph) as an offset, so tokens of different twins
   share a stratum, and a score that sums the tokens of a line. Why: most strata hold one token
   because twin is in the key (92% of strata cannot vary); pooling twins should raise the informative share well above 15%.
   Acceptance: the forecast at +-.6 clears 970 of 1,000 on counts alone, before any line is scored, and the
   unplanted arm stays at or below 2 of 20. Depends on T1681. About 1 h.
2. **T1681c, line lean at the plant size this design can see.** What: rerun this exact design with a plant
   of +-1.5 (the smallest grid shift at 97%), forecast, control and score. Why: it tells whether a lean of
   that size exists, and only that. A refuted result would say lines do not lean by an odds ratio of
   about 4.5, and nothing weaker. Acceptance: forecast at least 970 of 1,000 at +-1.5, control 18 of 20,
   the plan's decision rule with the verdict worded for that size. Depends on T1681. About 1 h.
3. Treat T1642 and T1659 (build-up and reset) as the line-level routes that do not need twins to share
   a paragraph and a third.

## Commands

From the repository root. `DL` is `../../voynich-log/dl`, `<scratch>` an empty folder. Python 3.10,
standard library, one process at below-normal priority.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `py -3.10 -B -s scripts/t1681_lean.py check` (self-test) | | 0 |
| `bash scripts/t1681_phase.sh cells DL GC2a IT2a` | 7cb8c169 | 0, 0 |
| `bash scripts/t1681_phase.sh forecast DL GC2a` (85 s) | c397c5ea | 0 |
| `bash scripts/t1681_repeat.sh DL <scratch>` (default hash seed) | this one | 0 |
| `bash scripts/t1681_repeat.sh DL <scratch> 0` (`PYTHONHASHSEED=0`) | this one | 0 |

The repeat made `cells_GC2a`, `cells_IT2a` and `forecast_GC2a` again in each of its 2 runs (6 outputs):
each exit 0 and byte-identical to the committed file under `cmp`. No value depended on the hash seed, so
seeds 1 to 4 were not run.

Not run, since the forecast failed: the `GC2a` control and unplanted arm, the `IT2a` forecast and
control, and both scores. `IT2a` was not scored because `GC2a` decides.

## Files

* `plan.md`: the rule, committed before any value it judges.
* `cells_GC2a.json`, `cells_IT2a.json`: tokens and V per line-pair cell, with the group counts.
* `forecast_GC2a.json`: the gate that failed, with the plant-size grid.
