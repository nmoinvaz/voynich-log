# T1746 plan: does a page shift its run-length twins from its top half to its bottom half?

Issue #1352. A new test, not a recount. T1712 and T1732 found that the run-length twins of one stroke
lean together page by page. T1630 found that lines shorten down a page. This test asks whether the
twins also move the same way from the top half of a page to the bottom half, page after page. No
decoding: word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* The issue, T1712's and T1732's READMEs, and the titles of T1630 and T1728.
* T1728 and T1724 committed half-page z scores that sum five twin classes, `e` and `i` among them,
  over 65 page pairs. The runner of this task has not opened or summed them.
* No task has computed a top-bottom difference of the run-length twins.
* One made-up calculation, no manuscript data: cells with the same long share in both halves and
  fewer tokens in the bottom half give a negative weighted log-odds difference. See "A known
  weakness".
* `scripts/t1746.py` has not been run on any manuscript file.

## Inputs

| File | Role |
|---|---|
| `dl/ivtff/IT2a-n.txt` | decides |
| `dl/ivtff/GC2a-n.txt` | beside it, never decides |
| `results/t1679/t1639_pairs.md` | T1712's twins: 12 `e`, 8 `i` (`aiiin`/`aiin` left out) |
| `scripts/t1696.py`, `t1679.py`, `t1663.py` | twins, loader, strata, redeal (imported unedited) |
| `results/t1679/cells_*.json` | T1679's strata, reproduced as a check |

The scripts stop on a SHA-256 other than the ones they name.

## Units

* Lines: T1712's loader lines (paragraph lines, locators `@` and `+`, 4 or more readable words).
  `GC2a` is rendered to EVA. Twin tokens are mid-line only: not the first or last readable word.
* Halves: a page with `n` lines has `m = n // 2`. Its first `m` lines are the top and its last `m` the
  bottom. The middle line of an odd page is left out. A page with one line gives nothing.
* Cell: a page and a twin (a class and a twin number). Choice: no other split, so no Currier language
  or line fifth inside a cell. A page has one language.

## Statistic

* In a half, `a` of a cell's `n` tokens are the longer form. Choice for zero counts: the log-odds are
  `ln((a + q) / (n - a + 1 - q))` with variance `1/(a + q) + 1/(n - a + 1 - q)`.
* `q` is the twin's longer-form share among all its mid-line tokens in that Currier language,
  `(K + .5) / (N + 1)`. It is fixed by the margins, so every shuffle and every made-up copy shares it.
* `d` = bottom log-odds minus top log-odds. `v` = the sum of the two variances.
* Statistic `T` = the sum of `d / v` over the sum of `1 / v`, over every cell with at least one token
  in each half. A positive `T` means more longer forms at the bottom.

## Null

* 10,000 draws. In each, every page's `2m` lines are shuffled and the first `m` are called top. Whole
  lines move, so words of one line stay together. `random.Random(1746)` once per file.
* The draws depend only on the lines, so every manuscript of a file, real or made up, meets the same
  10,000 shuffles.
* Two-sided: p = (1 + draws with `|T|` at or above the manuscript's `|T|`) / 10,001, slack 1e-9. So
  p < .01 means under 100 such draws, and p > .05 means 500 or more.

## Made-up manuscripts

T1696's strata: Currier language x class x twin x fifth of the line, over all mid-line twin tokens of
the file. The longer-form labels are redealt within each stratum, keeping its `N` and `K`, with each
token's odds multiplied by `exp(lean)`.

* Page lean, as T1712's independent plant: one lean per page, class and twin, normal, mean 0, SD .6.
* Shift: +.3 added to the lean of every token in a bottom half.
* **No-shift copy**: page leans only.
* **Shifted copy**: page leans and the shift. Choice: the forecast and the control keep the page leans,
  which T1712 found in the manuscript.

## Gates, in order

1. **Cells**: counts per half, with no label by half. Committed first.
2. **Size check**: 1,000 no-shift copies, `random.Random(17461)`. At most 20 may give p below .01.
3. **Forecast**: 1,000 shifted copies, `random.Random(17462)`. At least 970 must give p below .01 with
   `T` above 0. If it misses, the shift that gives 970 is searched: a grid from .35 to 1.50 in steps
   of .05, each screened on 200 copies (194 needed) and confirmed on 1,000.
4. **Positive control**: 20 shifted copies, `random.Random(17463)`. At least 18 must give p below .01
   with `T` above 0.

Each gate is committed before the next is run, and all of them before the score. The issue says the
size check is scored first; the task message says the positive control is run first. Choice: the
issue's order. Both come before the manuscript, and the seeds are separate, so no value depends on it.

A missed `IT2a` gate is **control-failed**: nothing later is run on either file and the manuscript is
not scored. A missed `GC2a` gate drops `GC2a` alone. The search of step 3 still runs.

If the test can pass at all, the chance of a gate missing by luck is small: .2% for the size check at
a true size of .01, and 2.1% for the control at a power of .97. The forecast is a coin flip only for a
test whose power is near .97.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **supported** (stroke counts shift down the page): p < .01. The sign of `T` is reported.
3. **refuted** (the habit holds down the page): p > .05.
4. **mixed**: otherwise.

**undecided** (abstain): no cell has a token in each half. A bug, a hash mismatch or a difference
between two runs stops the task. No bar changes after a value is seen.

## Reported, not deciding

* `e` and `i` apart, and each Currier language: the same shuffles on those cells.
* The other reading of the zero counts: `q = .5` in every cell (add one half). Its observed `T` and p,
  and on 200 no-shift (`Random(17464)`) and 200 shifted copies (`Random(17462)`), how many give p
  below .01.
* The forecast without page leans: 200 copies with the shift only, `random.Random(17465)`.
* The bias: the mean `T` of the 1,000 no-shift copies, beside the observed `T`.
* The shift against line length: per page, its own `T` over its cells, and the mean readable words per
  bottom line minus per top line. Spearman rho across pages, two-sided p from 10,000 shuffles of the
  pairing, `random.Random(17466)`.
* `GC2a`, the whole score.

## A known weakness

A half with fewer tokens has its log-odds drawn toward the correction's own odds, and cells weighted by
their own variance add to it. With a longer-form share of .8 and halves of 3 and 2 tokens, made-up
cells with no shift give `T` = -.131 under "add one half" and -.050 under the share correction. Equal
halves give 0. Shuffling lines cannot see this, since it swaps the halves both ways. Bottom halves of
real pages hold fewer words. The size check keeps every token in its place, so it measures the effect;
a test that it makes too liberal fails there.

## Commands and reproducibility

Python 3.14, standard library, at most 2 processes (one per file) at `nice -n 10`.

```
python3.14 -B -s scripts/t1746.py check
bash scripts/t1746_phase.sh cells <dl>
bash scripts/t1746_phase.sh size <dl>
bash scripts/t1746_phase.sh forecast <dl>
bash scripts/t1746_phase.sh control <dl>
bash scripts/t1746_phase.sh score <dl>
bash scripts/t1746_repeat.sh <dl> <scratch>
```

The first run uses `PYTHONHASHSEED=0`. The repeat remakes every output into `<scratch>` under seed 1,
and the cells, control and score again under 2, 3 and 4, and compares each with `cmp`.
