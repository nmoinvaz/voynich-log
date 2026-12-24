# T1714 plan: does the page lean fade with page distance?

Issue #1319. A new test, not a recount. T1701 found the page lean carries to the next page. This test
asks whether pages two apart still lean alike more than distant pages. No decoding: word forms and
their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1701's report, plan and script: consecutive `r` .459, far (3 or more apart) `r` .139, `D` .320,
  1,000 of 1,000 planted copies at a lag coefficient of .7.
* T1701's page scores are committed. This plan's author did not open them.
* T1674's script has a by-distance profile of the three glyph-pair score. Its output was not read.
* No pair count or correlation by distance has been computed on T1701's classes.
* `scripts/t1714_run.py` has run only its self-test, on made-up data.

## Inputs

| Input | Role | Checked by |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `t1663.py` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `t1663.py` |
| `scripts/t1701_run.py` | page scores, strata, shuffle, pooling | SHA-256 in `t1714_run.py` |
| `results/t1701/pages_*.json` | the page scores must equal these | SHA-256 in `t1714_run.py` |

`t1701_run.py` checks the hashes of the loader, twin lists and T1663's and T1679's scores it reads.

## Units

* **Classes, page scores, strata:** T1701's, unchanged. Five classes (ch/sh, o/qo, t/k, `e` runs,
  `i` runs), `z = (O - E) / sqrt(V)` per page and class, pages with `V` at least 4, strata by Currier
  language x class x twin x fifth of the line.
* **Current order:** IVTFF file order. A foldout panel is a page of its own.
* **Distance:** the difference of places among all pages of the quire in the file, scored or not.
* **Pairs:** both pages in one quire and Currier language (`$L`, missing being its own group), both
  scored in the class. Distances 1 to 6. **Far:** 4 or more apart. Far holds distances 4 to 6 too.
* **Sheet:** `$B` within a quire. `d = 2` pairs are split into same sheet and different sheets.

## Statistic and null

* `D2_c` = Pearson `r` (earlier, later) over class `c`'s pairs two apart, minus `r` over its far
  pairs, pooled over quires.
* `D2` = mean of the `D2_c`, weighted by each class's pairs two apart, as T1701 weights.
* A class with fewer than 3 pairs in either list, or an undefined `r`, has weight 0.
* **Null:** T1701's 10,000 page orders with seed 1714. Each shuffles the pages of one quire and
  language among their places. Pairs are rebuilt from places. One set of orders serves every class.
* One-sided `p = (1 + orders with D2 at or above the observed) / 10,001`, slack 1e-9.

## Planted copies

* **Choice:** "page lean follows a first-order chain" is read as T1674's and T1701's plant: the
  planted log-odds per page follow the chain, not the measured score. So the lag-1 correlation of the
  planted log-odds is .459. Along each quire's pages in file order, `t = .459 x previous + noise`.
* **Choice:** every page's planted lean has SD .840, as in T1701 (noise SD .6, lag .7). The noise SD
  is `.840 x sqrt(1 - lag^2)`, so only the memory differs from T1701's plant.
* Each class gets its own chain. Labels are redealt within strata with odds moved by `exp(t)`.
* The measured `r` of planted page scores is lower than .459, because each score carries counting
  noise. The forecast records the planted copies' median pooled `r(1)`, `r(2)` and `r(far)`, so the
  gap to T1701's measured .459 is visible.
* The other reading of T1701's SD (noise SD .6, so a lean SD of .675) is run on 200 copies, reported
  and not deciding.

## Order of work and gates

1. **Cells:** pages and pairs per class and distance, and the `d = 2` sheet split. No `O - E`.
2. **Forecast**, counts alone: 1,000 planted copies (`random.Random(17141)`). At least 970 must give
   `p < .01`. Cells and forecast are committed before any `r` of the manuscript.
   * On a miss: **control-failed**, and nothing more is computed on the manuscript. The lag-1 that
     gives 97% is searched: .48 to .90 by .02, 200 copies each (same seed), the first with at least
     194 that also has at least 970 of 1,000.
3. **Positive control** (decides), scored first: 20 planted copies (`random.Random(17142)`). At least
   18 must give `p < .01`, else **control-failed** and the manuscript is not scored.
4. Beside it, no bar: 20 unplanted redeals (`random.Random(17143)`), with the counts under .01 and
   .05.
5. **Score.** The page scores are rebuilt and must equal T1701's committed ones.

`GC2a` runs the same gates. A `GC2a` gate failure drops `GC2a` alone. An `IT2a` failure stops both.

## Decision, from `IT2a` only

1. **control-failed:** an `IT2a` gate missed.
2. **supported** (pages two apart are still alike): `p < .01`.
3. **refuted** (only neighbors share the lean): `p > .05`.
4. **mixed:** otherwise.

The issue's rule has no undecided branch. Abstain (no verdict, report the fault) on a bug, a hash
mismatch, page scores that differ from T1701's, or two runs that differ. No bar changes after a value
is seen.

**Choice:** "refuted" is read as the issue labels it. A `p` over .05 shows no excess at distance two.
It does not prove the excess is zero.

## Reported, not deciding

* `r(d)` for `d` = 1 to 6 and far, pooled over classes, each class weighted by its pairs at that
  distance. So the far value here differs a little from `D2`'s, which uses the `d = 2` weights.
* **Choice:** two intervals per `r(d)`: a 95% bootstrap over quires (10,000 draws,
  `random.Random(17145)`, one draw for all distances and classes), and the shuffle's middle 95%.
* **Choice:** the decay rate is the `b` of `r(d) - r(far) = a x b^(d-1)`, fitted over `d` = 1 to 6 by
  least squares weighted by pairs, `b` on a grid of .01 from 0 to 1. Its bootstrap interval keeps the
  draws with `a` above 0.
* `d = 2` pairs on one sheet and on different sheets, each against all far pairs, with `p`.

## What the statistic cannot tell apart

* A drifting hand from anything else that changes slowly inside a quire and is not in the strata:
  section, hand, subject, exemplar or ink.
* The current order from the writing order. A lean that faded in writing order could be hidden by
  rebinding.
* Pages two apart on one sheet occur only across a quire's center fold, so that split is small.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, 2 processes, one per file.

```
python3.14 -B -s scripts/t1714_run.py check
bash scripts/t1714_phase.sh cells    <dl>
bash scripts/t1714_phase.sh forecast <dl>
bash scripts/t1714_phase.sh search   <dl>    (only after a missed forecast)
bash scripts/t1714_phase.sh control  <dl>    (only after a passed forecast)
bash scripts/t1714_phase.sh score    <dl>    (only after a passed control)
bash scripts/t1714_repeat.sh <dl> <scratch>
```

The first run uses `PYTHONHASHSEED=0`. The repeat remakes every phase that ran into `<scratch>` under
`PYTHONHASHSEED=1` and compares with `cmp`. A difference would be traced with seeds 0 to 4.
