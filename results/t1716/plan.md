# T1716 plan: do the twins of one glyph pair lean together against a null that keeps each twin's own page lean?

Issue #1321. A new test, not a recount. T1663 found that each page leans to one form of the twin
words (ch/sh, o/qo, t/k). T1712 asked whether run-length twins share such a lean, against a null that
keeps each twin's own page lean. This is T1712's design on T1663's twins. No decoding: word forms and
their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* The issue, and T1663's plan and script. T1663 and T1680 are known to the runner by their one-line
  outcomes: a page lean exists, and the three pairs lean apart from each other. T1712's and T1696's
  results on run-length twins have been read.
* T1663's deciding value pools the twins of a pair on a page, so it already holds their cross
  products. A positive mean product would be no surprise.
* T1695 asks the same question with a null that keeps no lean. `origin` holds no result of it, and no
  product of two twins' `z` has been seen for these pairs.
* `scripts/t1716.py` has run only its self-test, on made-up data with T1712's, T1696's and T1679's.

## Inputs

| File | Role |
|---|---|
| `dl/ivtff/IT2a-n.txt` | decides |
| `dl/ivtff/GC2a-n.txt` | exploratory |
| `results/t1607/pairs.json` | twin lists (T1663's) |
| `results/t1663/cells_*.json` | T1663's cells, reproduced as a check |
| `scripts/t1663.py`, `t1696.py`, `t1712.py` | loader and strata, cells and plants, null and gates |

The scripts stop on a SHA-256 other than the one they or `t1663.py` name.

## Units and statistic

* T1663's loader, mid-line tokens and twins: 19 ch/sh, 23 o/qo and 25 t/k for both files, `GC2a`
  rendered to EVA. A is ch, o or t. A stratum is Currier language x pair x twin x fifth of the line.
  A missing `$L` is its own language, `?`.
* Cell: a page, a pair and a twin, kept with summed `V` at least 1 (T1696's and T1712's floor).
  `z = (O - E) / sqrt(V)`, over the cell's strata. This is what the issue's "token-weighted page z" is
  taken to mean.
* Statistic: the mean of `z_j z_k` over every unordered pair of distinct twins of one glyph pair on
  one page, pooled over pages and glyph pairs.

## Null

* 10,000 draws. In each, the `z` of one twin in one Currier language are permuted among the cells of
  that twin and language, separately for every twin. Each twin keeps its own values, so its own lean.
* Choice: all of a twin's cells take part, including a page where no other twin of its pair qualifies.
* `random.Random(1716)` once per file. The draws depend only on the cells, so every manuscript of a
  file, real or made up, meets the same 10,000 permutations.
* One-sided: p = (1 + draws at or above the manuscript's statistic) / 10,001, slack 1e-9.
* A made-up manuscript gets its own null, from its own `z`.

## Made-up manuscripts

T1696's `planted`: within each stratum the labels are redealt with each token's odds of A multiplied
by `exp(lean)`, keeping the stratum's `N` and `K`. A token in two pairs is redealt in each pair on its
own.

* Independent plant: one lean per page, pair and twin, normal with mean 0 and SD .6.
* Shared plant: one lean per page and pair, +.6 or -.6 by a fair coin, added to every twin of the pair
  on the page. The forecast and the control both use it.

## Gates, in order

0. **Counts**: `cells_<file>.json` holds tokens and `V` per cell, no `E`, `K` or `O`.
1. **Calibration**: 20 independent-plant copies, `random.Random(17161)`. At most 1 may give p below
   .01. Else **control-failed**, and nothing more is run.
2. **Power forecast**, from counts alone: 1,000 shared-plant copies, `random.Random(17162)`. At least
   970 must give p below .01. Else **control-failed**.
3. **Positive control**: 20 shared-plant copies, `random.Random(17163)`. At least 18 must give p below
   .01. Else **control-failed**, and the manuscript is not scored.

Each gate is committed before the next is run, and all of them before the score. The message from the
coordinator asks for calibration first and the positive control before the manuscript. This order
meets both.

`GC2a` runs the same gates. A `GC2a` gate failure drops `GC2a` and leaves `IT2a` alone. An `IT2a`
failure stops both.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **supported** (one habit per letter pair per page): p < .01.
3. **refuted**: p > .05.
4. **mixed**: otherwise.

**undecided** (abstain): no page and pair has two qualifying twins. A bug, a hash mismatch or a
difference between two runs stops the task. No bar changes after a value is seen.

A supported result would say that twins of a pair agree on a page by more than chance alignment of
their own leans. It would not by itself say that a scribe's pen caused it.

## Reported, not deciding

* Each glyph pair, each Currier language, and each pair within each language, from the same draws.
* Choice: the deciding cells with `z` permuted only among pages of one section (`$I`), hand (`$H`) and
  language. It shows how much of the alignment goes with section or hand.
* Choice: the size of the test, 1,000 independent-plant copies of `IT2a`, `random.Random(17164)`. The
  20-copy gate alone cannot tell a true size of .01 from one of .05.
* `GC2a`, the whole score.

## A known weakness

A cell's `z` spreads more where the page holds more tokens if the twin leans by page. Pages with many
tokens hold many for every twin, and the permutation parts them. The null may therefore be too narrow
under independent leans. The calibration and the size count measure this.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

```
python3.14 -B -s scripts/t1716.py check
bash scripts/t1716_phase.sh cells <dl>
bash scripts/t1716_phase.sh calibration <dl>
bash scripts/t1716_phase.sh forecast <dl>
bash scripts/t1716_phase.sh control <dl>
bash scripts/t1716_phase.sh score <dl>
python3.14 -B -s scripts/t1716.py size IT2a <dl>
bash scripts/t1716_repeat.sh <dl> <scratch>
```

The first run uses `PYTHONHASHSEED=0`. The repeat remakes every output into `<scratch>` under seed 1,
and the cells, calibration, control and score again under 2, 3 and 4, and compares each with `cmp`.
