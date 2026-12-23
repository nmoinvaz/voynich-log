# T1673: does each line lean to one twin form beyond its paragraph?

**Verdict: control-failed.** The power forecast for `GC2a` (the deciding file) failed its bar: 37 of
1,000 planted copies rose above the null's 99th percentile, where 970 were needed. By the plan, the
scored part stops. No line of `GC2a` or `IT2a` was scored, and the positive control was not run. The
question, whether lines lean beyond their paragraph, is left open by this design, not answered.

## Deciding values

| Value | Result | Bar | Met |
|---|---:|---|---|
| `GC2a` forecast: planted copies above the null 99th percentile | 37 of 1000 | at least 970 | no |
| `GC2a` positive control (20 planted copies) | not run | at least 18 of 20 | stopped by the forecast |
| `GC2a` unplanted arm (20 copies, not deciding) | not run | | stopped by the forecast |
| p of the mean z² | not computed | < .01 supported, > .05 refuted | |

| Mean z² of | `GC2a` |
|---|---:|
| Permutation null: median, 99th percentile, largest | 0.999, 1.335, 1.629 |
| Planted copies (±.4 log-odds per line): lowest, median, highest | 0.657, 1.063, 1.503 |

A plant of ±.4 per line moves the median statistic from 0.999 to 1.063, which is about one fifth of the
distance to the null's 99th percentile. The planted copies overlap the null.

## Why the design has no power

The strata hold the paragraph, twin, fifth of the line and Currier language. Most strata then hold one
or two tokens, which cannot vary. Counts, from the files committed before any value was computed:

| | `GC2a` | `IT2a` |
|---|---:|---:|
| Lines with a twin token, in paragraphs of 3 or more kept lines | 3,230 | 3,197 |
| Twin tokens in those lines | 13,925 | 13,483 |
| Strata that can vary | 587 | 615 |
| Line-pair cells with V at least .5 (the statistic's cells) | 72 | 76 |
| Tokens in those cells | 301 | 278 |
| Paragraphs holding a cell | 33 | 41 |

So 2.2% of the tokens (`GC2a`) enter the statistic, over 72 cells. In `GC2a` the cells' V runs from
0.50 to 0.94 (median 0.57), so each cell is close to one binary draw. A ±.4 shift in log-odds changes
the A probability of such a draw by about 10 points, and the mean z² over 72 such cells moves by far
less than its null spread. Lag-1 pairs: 7 in `GC2a`, 9 in `IT2a`. First lines: 6 cells in `GC2a`.

This was visible from counts alone, which is what the forecast is for. It is the plan working.

## Where the task or the plan was wrong

* The issue's fixed rule (paragraph in every stratum, V at least .5) leaves too few informative
  tokens at line level. The forecast should have been run on the counts before the plan froze the
  strata. The plan could not know this, since it was written before the counts.
* No bar, stratum or cell rule was changed after seeing the forecast.
* Paragraph and "kept line" were choices in the plan. Paragraph-first (`*`) lines are not read by
  T1607's loader, so the paragraph's first line is mostly absent. A different loader reading would
  change the counts above, though it cannot add many informative strata.
* The forecast checks power for a plant of ±.4 per line only. A larger lean, or a statistic that
  uses every token, might have power. That is not tested here.
* A Windows checkout holds committed files with CRLF line endings. `scripts/t1673.py` takes the
  SHA-256 of the LF text, so the digests of `results/t1607/pairs.json` and the data files match the
  ones in T1663's plan. No other change to T1663's code.

## Recommended tasks

1. **T1673b, line lean with a pooled stratum.** What: the same planted forecast, with strata of
   paragraph x pair x twin, with the fifth of the line moved from the strata to a covariate (or
   fifth held in three bins), and a statistic that sums over all line tokens (a score test per line,
   no V cutoff). Why: the current strata leave 2% of the tokens informative. Acceptance: the
   forecast clears 970 of 1,000 at ±.4 on counts alone before any line is scored, and the unplanted
   arm stays at or below 2 of 20. Depends on T1663. Cost: about 1 h.
2. **T1673c, line lean from a larger plant.** What: report the plant size at which this design's
   forecast passes (a sweep of log-odds shifts, from counts only). Why: it states what lean this
   data could ever show at line level. Acceptance: a table of shift against power. Depends on none.
3. Treat T1642 and T1659 (build-up and reset) as the more promising line-level routes, since they
   do not need twins to share a paragraph and a fifth.

## Commands

From the repository root. `DL` is `../../voynich-log/dl`, `<scratch>` an empty folder. Python 3.10,
standard library, one process at below-normal priority.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `py -3.10 -B -s scripts/t1673.py check` (self-test) | | 0 |
| `bash scripts/t1673_phase.sh cells DL GC2a IT2a` | f98ea9dd | 0, 0 |
| `bash scripts/t1673_phase.sh forecast DL GC2a` | e7014d04 | 0 |
| `bash scripts/t1673_repeat.sh DL <scratch> [HASHSEED]` | this one | 0 |

Not run, since the forecast failed: the `GC2a` control, the `IT2a` forecast and control, and both
scores. The repeat made `cells_GC2a`, `forecast_GC2a` and `cells_IT2a` again, once with the default
hash seed and once under each `PYTHONHASHSEED` 0 to 4: 6 runs, all exit 0, all byte-identical to the
committed files. No value depends on hash seed.

## Files

* `plan.md`: the rule, committed before any value it judges.
* `cells_GC2a.json`, `cells_IT2a.json`: tokens and V per line-pair cell, with the group counts.
* `forecast_GC2a.json`: the gate that failed.
