# T1677: does a recount reproduce T1669's page lean with neighbors held fixed?

**Verdict: supported.** All 1,198 deciding checks match and the gates and the call follow. On `ZL3b`
the recount gets `x / x0` .675 and p .0001. One sentence of T1669's report, which decides nothing,
does not reproduce: the manuscript's ratio is not below the calibration's 5th percentile here.

## Deciding values (`ZL3b` unless said)

| Value | T1669 | Recount | Result |
|---|---|---|---|
| Mid-line twin words / token entries / in two pairs | 9,759 / 14,203 / 4,444 | the same | match |
| Dropped neighbors, previous / next | 30 / 24 | the same | match |
| Classes, previous; next | y r n l s; o ch q sh d | the same | match |
| Cells / pages | 187 / 83 | the same | match |
| `z` of 187 cells, with and without keys | `cells`, `score` JSON | 374 values | match |
| `V` with keys / without | .74 | .737 | match |
| Forecast, planted copies above the null q99 | 1000 of 1000 | 1000 of 1000 | match, gate passes |
| Positive control | 20 of 20 | 20 of 20 | match, gate passes |
| `x0` / `x` | 2.892 / 1.951 | 2.8922 / 1.9510 | match |
| `x / x0` | .675 | .6746 | match |
| p of the keyed statistic | .0001 (0 of 10,000) | .0001 (0 of 10,000) | match |
| Calibration `x / x0`, median of 200 | .77 | .792 (tolerance .031) | match |
| Neighbors alone, mean excess | .41 | .412 (tolerance .012) | match |
| `IT2a` `x / x0` | .73 | .734 | match |
| Currier A: cells, `x0`, `x` | 14, .43, .33 | 14, .433, .335 | match |
| Currier A: p with / without keys | .17 / .13 | .170 / .124 (tolerance .026 / .024) | match |
| Call | supported | supported | follows |

The plan also names the loaded lines. T1669 logs no `ZL3b` line count (the recount has 3,845), so only
the `GC2a` count in `pairs.json` is compared (3,840, match).

Twins rebuilt from `GC2a` are the same 19, 23 and 25 as `results/t1607/pairs.json`, with the same
counts.

The side rows also match: the null median and q99, the per-pair and Currier B rows, both single-key
rows, `IT2a` and T1663's design. `checks.csv` has every row, with each failing case as `file:line`.

## What does not reproduce

`results/t1669/README.md:42`: "`ZL3b` sits just under the calibration's 5th percentile, so the
neighbors take a little more than dilution does."

| Calibration of 200 copies | 5th percentile | Manuscript .675 is |
|---|---:|---|
| T1669 | .683 | below |
| Recount, cells as T1669 chooses them | .672 | above |
| Recount before reading the code, cells from each copy | .677 | below |

The percentile itself matches within tolerance. Which side of it the manuscript falls on depends on
the draws. "At about the 5th percentile" is as much as the calibration supports. The median ratio is
above the manuscript's in all three.

## Unstated steps

Line numbers are in the scripts at `f9bf48c7` on `runs/i1272-t1669`. Numbers above are judged under the
reviewed code's convention. "Alternative" rows are recomputed on `ZL3b`; T1669's loader keeps the
letters inside braces, so no older loader was needed.

| Step | T1669's plan | Convention taken | Where | Alternative, effect |
|---|---|---|---|---|
| `{...}` groups | not said | braces go, letters stay | `t442_ivtff.py:25` | letters deleted: 9,802 words, `x / x0` .667 |
| Apostrophes | not said | removed from words | `t1600.py:42` | kept (86 loci): 9,750 words, `x / x0` .673 |
| Token place (mid-line, fifth) | not said for dropped words | counted after dropped words leave | `t1669.py:57-68`, `t1663.py:79-83` | not computed |
| Dropped neighbor | choice: holds its place, value `dropped` | the same | `t1669.py:27-40` | not computed |
| Class types | choice: distinct types of loaded lines | the same | `t1669.py:43-50` | all kept word tokens: 188 cells, `x / x0` .669 (`IT2a` 183, .732) |
| "Ranking by neighbor tokens" (report) | not said which tokens | neighbors of the twin token entries | `t1669.py:66-75` | all kept words: previous y n l r o, not the same five |
| Calibration: cells scored | not said | the keyed design's real cells | `t1669.py:169` | cells from each copy: median .778, not .792 |
| Calibration: cells with `V` 0 | not said | left out of the mean | `t1669.py:148-150` | none arose |
| Median and percentiles | "as T1663" | smallest value with q% at or below | `t1663.py:191-193` | mean of the two middle copies: median .778 against .777 (each copy's cells) |
| p | "as T1663" | `(1 + hits) / (1 + n)`, slack 1e-9 | `t1663.py:196-198` | not computed |
| `V >= 2` | at least 2 | exact fractions | `t1663.py:105` | the same |
| Neighbors alone: draws | 10,000 redeals in keyed strata | new `Random(1669)`, so the keyed null's redeals | `t1669.py:208-218` | not computed |

The "ranking" sentence is right under the code's reading: the neighbors of the token entries give the
same five on each side of `ZL3b`, and on `IT2a` swap `y` for `sh`.

## How independent this is

* The counts in `blind/recount.json` were committed (5b4d2d55) before this session opened any script of
  T1669, T1663, T1607 or T1600. They give the same verdict and the same exact values.
* The loader and twin code are reused from this runner's own T1668 recount. In an earlier task (T1658)
  this runner read `t1600.py`, `t442_ivtff.py` and `t442_load.py`. So the loader is not fully blind.
* This runner recounted T1652 (T1658) and T1661 (T1668), and wrote T1615 and T1640.
* After the blind counts the recount script took the code's calibration cells and lower median, and
  gained the values T1669 logs that it had not yet computed. No exact deciding value changed.
* The plant and the redeals use a different sampler from T1669's, with the same distribution. So draw-based
  values are compared by standard errors, not digit for digit.

## Departures from the plan

* JSON numbers are compared at a relative 1e-12, not to the last printed digit: they print 17 digits
  and the two scripts sum in different orders. The largest difference is 9.4e-16.
* The check script compares 67 further values that decide nothing and have no usable SE, such as the
  largest of 10,000. They are marked `report`.

## Checks and commands

From the worktree root. `DL` is `~/Source/voynich-log/dl`, `<out>` a scratch folder. Python 3.10,
standard library, one process, below-normal priority. `T` is `results/t442/t442b_tables.json`.

| Command | Runs | Exit |
|---|---|---|
| `t1677_recount.py DL/ivtff T <out>` (blind, 50a0f3a6), `PYTHONHASHSEED` 0 and 4 | 2 | 0, 0; `cmp` 0 |
| `py -3.10 -B -s scripts/t1677_recount.py DL/ivtff T <out>`, seeds 0 and 4 | 2 | 0, 0 |
| `py -3.10 -B -s scripts/t1677_compare.py <out>/recount.json DL/ivtff T <out>` | 2 | 1, 1 (the one row above) |
| `cmp` of `recount.json`, `checks.csv`, `unstated.csv` between the two runs | 3 | 0, 0, 0 |
| the compare command with `--mutate` | 1 | 1, as it must |

`--mutate` shifts `x0` by .001, one cell's `z` by 1e-6, the entry count by 1 and the null hits to 600.
The check failed 9 deciding rows and caught all four.

A run takes about 11 minutes. The compare step needs `runs/i1272-t1669` and `runs/i1210-t1607` fetched.

## Files

* `plan.md`: tolerances and deciding rows, committed before any check.
* `blind/recount.json`: the counts made before reading the code.
* `recount.json`: the final counts. `checks.csv`: every comparison. `unstated.csv`: the alternatives.
* `run.log`: exit codes and times.
* `scripts/t1677_recount.py`, `scripts/t1677_compare.py`.
