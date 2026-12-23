# T1701 plan: does the page lean carry across the page turn, pooled over five choices?

Issue #1305. A new test, not a recount. T1674 (three glyph pairs) and T1689 (`e` and `i` runs) each
stopped at their power forecasts, before any correlation between pages. This test pools the five. No
decoding: word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1663's and T1679's page scores (`z` per page and class, strata by Currier language) are published.
  This plan's author did not read them.
* T1674's plan, script and report: 937 of 1,000 planted copies, 80 consecutive and 504 far pairs in
  `IT2a` for one page score over the three glyph pairs. T1689's plan and forecast: 878 of 1,000, 44
  and 366 pairs for one score over `e` and `i`. T1680's report: the three glyph-pair leans show no
  link.
* No statistic over page order has been computed on any of these scores.
* `scripts/t1701_run.py` has run only its self-test, on made-up data.

## Inputs

| Input | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t1607/pairs.json` | glyph twin lists | `8ec2d1bbddac7bff2ba4aa80d90934f56f368eb202c8717d018e8582e0c01a5b` |
| `scripts/t1663.py` | loader, strata, cells, redeal | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |
| `scripts/t1674.py` | page pairs, plant, Pearson `r` | `3c2861dd456d9022f5aaeca9ece437492ce02961e115006f7893ea98b1b79769` |

The branch is based on `runs/i1277-t1674`, which lacks T1679. `scripts/t1679.py`, its twin list and
its page scores are read from `origin/main` at `ddb07c125da189dd55ae30133f50dd7f5a71fd59`, with
their hashes checked (`BLOBS` in the script). Quire map: each page header's `$Q`, as T1674.

## Units

* **Classes:** ch/sh, o/qo, t/k (the `A` form as A), from T1663's design; `e` runs and `i` runs (the
  longer form as A), from T1679's. Mid-line twin tokens of paragraph lines. Stratum = Currier
  language x class x twin x fifth of the line. A token in two classes counts in each.
* **Page score** of a class: `z = (O - E) / sqrt(V)` of the page's cell in that class. A page enters
  a class if that `V` is at least 4. A page has one cell per class, so T1663's and T1679's lower cell
  floors never bind. The scores must equal the published ones to 1e-9, or the run stops.
* **Choice:** strata by Currier language only, as T1663's and T1679's deciding scores. T1674 held
  section and hand too; that reading is reported, not deciding.
* A page is an IVTFF page id. Foldout panels are separate pages.

## Pairs

T1674's, taken for each class over that class's scored pages.

* Distance is the difference of places among all pages of the quire in the file.
* Consecutive: difference 1. Baseline ("far"): difference 3 or more. Both pages in the same quire and
  Currier language (`$L`, a missing value being its own group `?`), both scored in the class.
* Same leaf: same folio number, recto then verso. Facing: different folio numbers, verso then recto.

## Statistic and null

* `D_c` = Pearson `r` (earlier score, later score) over class `c`'s consecutive pairs minus `r` over
  its far pairs, pooled over quires.
* `D` = mean of the `D_c`, weighted by each class's consecutive pairs.
* **Choice:** a class with fewer than 3 consecutive or 3 far pairs, or an undefined `r`, has weight 0.
* **Null:** 10,000 page orders from `random.Random(1701)`. Each shuffles all pages of one quire and
  language among the places those pages hold, scored or not. A page keeps all its scores as it moves.
  Places keep their quire, language, leaf and side. Pairs are then rebuilt from places by the rule
  above, so a class's pair count, and its weight, vary with the order. One set of orders serves every
  class.
* One-sided `p = (1 + orders with D at or above the observed) / 10,001`, slack 1e-9. `p < .01` means
  at most 99 orders reach the observed.
* **Choice:** a second null is reported, not deciding. Pairs stay as observed and each class's scores
  move only among its own scored places, ordered by the same page orders. It is T1674's null per
  class.

## Planted copies

For each class on its own, a copy keeps every stratum's size and `A` count and redeals the labels
with each token's odds multiplied by `exp(t)`, `t` its page's planted log-odds in that class. Along
each quire's pages in file order, `t = .7 x previous + noise`, drawn apart for each class. It uses no
observed label.

* **Choice:** "SD .6" is the SD of the noise, as T1674 and T1689. A quire's first page is drawn with
  SD `.6 / sqrt(1 - .49)` = .84, so every page has that SD.
* The other reading (`t` itself with SD .6) is run on 200 copies and reported, not deciding.
* The plant gives shared tokens independent leans in each class. Real shared tokens would tie two
  classes' scores together, which the forecast does not show. The cells file counts them.

## Order of work and gates

1. **Cells**: pages per class, `V`, tokens and pair counts. No `O - E`. Committed first.
2. **Forecast**, counts alone: 1,000 planted copies (`random.Random(17011)`). At least 970 must give
   `p < .01`, else **control-failed** and no page score is computed. A failing copy's orders stop at
   the 100th hit. Committed before any correlation of the manuscript.
   * On a miss, the SD that gives 97% is searched: noise SD .7 to 2.0 by .1, 200 copies each, the
     first with at least 194 confirmed on 1,000 (same seed).
3. **Positive control** (decides): 20 planted copies (`random.Random(17012)`); at least 18 must give
   `p < .01`, else **control-failed** and the manuscript is not scored.
4. **Negative control**, beside it, no bar and not deciding: 20 unplanted redeals
   (`random.Random(17013)`); the counts with `p < .01` and `p < .05` are reported. About 0 and 1 are
   expected. Committed with the positive control.
5. **Page scores**, committed before any correlation of the manuscript.
6. **Score.**

`GC2a` runs the same gates. A `GC2a` gate failure drops `GC2a` alone. An `IT2a` failure stops both.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **supported** (the lean runs on across the page turn): `p < .01`.
3. **refuted**: `p > .05`.
4. **mixed**: otherwise.

The issue's rule has no undecided branch. Abstain (no verdict, report the fault) on a bug, a hash
mismatch, a page score that differs from the published one, or two runs that differ. No bar changes
after a value is seen.

## Reported, not deciding

* Each class: `r` consecutive and far, `D_c`, `p`, the middle 95% of its null.
* Same-leaf and facing consecutive pairs, each against all far pairs, with `p`; their difference.
* The same by Currier language. A list with no class of 3 consecutive pairs gets its counts only.
* Section and hand also held; the fixed-pairs null.

## What the statistic cannot tell apart

* A sitting that spans pages from anything else that changes slowly inside a quire and is not in the
  strata: section, hand, subject, exemplar or ink. The section and hand reading bears on two.
* A writer's habit from a transcriber's, mostly for run lengths, which are stroke counts read by eye.
* A bound book from flat sheets, only weakly. The same-leaf and facing rows bear on it.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, 2 processes, one per file.

```
python3.14 -B -s scripts/t1701_run.py check
bash scripts/t1701_phase.sh cells    <dl>
bash scripts/t1701_phase.sh forecast <dl>
bash scripts/t1701_phase.sh control  <dl>
bash scripts/t1701_phase.sh pages    <dl>
bash scripts/t1701_phase.sh score    <dl>
bash scripts/t1701_repeat.sh <dl> <scratch>
```

The first run uses `PYTHONHASHSEED=0`. The repeat remakes every phase that ran into `<scratch>` under
`PYTHONHASHSEED=1` and compares with `cmp`. A difference would be traced with seeds 0 to 4.
