# T1712 plan: do run-length twins lean together against a null that keeps each twin's own page lean?

Issue #1317. A new test, not a recount. T1696 found that the run-length twins of one stroke lean the
same way on a page, against a null with no lean at all. That null is too narrow when each twin leans
by page on its own. Here the null keeps each twin's own page leans and breaks only which page of one
twin meets which page of another. No decoding: word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* The issue. The runner also ran T1696, so it knows T1696's observed mean products (`IT2a` 1.042,
  `GC2a` .932; `e` .533, `i` 2.714), its p values, and that its independent-twin copies reached .137
  (`IT2a`) and .194 (`GC2a`). **The observed statistic of this test is therefore not blind.** Its p
  under the new null has not been computed, and no `z` of one twin has been summed by itself.
* `scripts/t1712.py` has run only its self-test, on made-up data with T1696's and T1679's.

## Inputs

| File | Role |
|---|---|
| `dl/ivtff/IT2a-n.txt` | decides |
| `dl/ivtff/GC2a-n.txt` | exploratory |
| `results/t1679/t1639_pairs.md` | twin lists |
| `results/t1696/cells_*.json` | T1696's cells, reproduced as a check |
| `results/t1696/score_*.json` | T1696's observed values, reproduced as a check at score time |
| `scripts/t1696.py`, `t1679.py`, `t1663.py` | cells, z, statistic, plants |

The scripts stop on a SHA-256 other than the one they or `t1696.py` name.

## Units and statistic (T1696's, unchanged)

* Mid-line words, `GC2a` rendered to EVA, 12 `e` and 8 `i` twins per file (`aiiin`/`aiin` left out),
  the longer form as A. A stratum is Currier language x class x twin x fifth of the line.
* Cell: a page, a class and a twin, kept with summed `V` at least 1. `z = (O - E) / sqrt(V)`.
* Statistic: the mean of `z_j z_k` over every unordered pair of distinct twins of one class on one
  page, pooled over pages and classes. `IT2a` has 323 cells and 574 products.

## Null

* 10,000 draws. In each, the `z` of one twin in one Currier language are permuted among the cells of
  that twin and language, separately for every twin. Each twin keeps its own values, so its own lean.
* Choice: all of a twin's cells take part, including a page where no other twin of its class
  qualifies. Its `z` can move to a page that enters products.
* `random.Random(1712)` once per file. Choice: the draws depend only on the cells, so every
  manuscript of a file, real or made up, meets the same 10,000 permutations.
* One-sided: p = (1 + draws at or above the manuscript's statistic) / 10,001, slack 1e-9.
* A made-up manuscript gets its own null, from its own `z`.

## Made-up manuscripts

T1696's `planted`: within each stratum the labels are redealt with each token's odds of the longer
form multiplied by `exp(lean)`, keeping the stratum's `N` and `K`.

* Independent plant: one lean per page, class and twin, normal with mean 0 and SD .6.
* Shared plant: one lean per page and class, +.6 or -.6 by a fair coin, added to every twin of the
  class on the page. Choice: the coin, as the issue says "plus or minus .6". The forecast and the
  control both use it.

## Gates, in order

1. **Calibration**: 20 independent-plant copies, `random.Random(17121)`. At most 1 may give p below
   .01. Else **control-failed**, and nothing more is run.
2. **Forecast**, from counts alone: 1,000 shared-plant copies, `random.Random(17122)`. At least 970
   must give p below .01. Else **control-failed**.
3. **Positive control**: 20 shared-plant copies, `random.Random(17123)`. At least 18 must give p
   below .01. Else **control-failed**, and the manuscript is not scored.

Each gate is committed before the next is run, and all three before the score. The coordinator's
message asks for the calibration first and the positive control before the manuscript; this order
meets both.

`GC2a` runs the same gates. A `GC2a` gate failure drops `GC2a` and leaves `IT2a` alone. An `IT2a`
failure stops both.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **supported** (a shared stroke-count lean per page): p < .01.
3. **refuted**: p > .05.
4. **mixed**: otherwise.

**undecided** (abstain): no page and class has two qualifying twins. A bug, a hash mismatch or a
difference between two runs stops the task. No bar changes after a value is seen.

## Reported, not deciding

* **The size of the test**: 1,000 independent-plant copies of `IT2a`, `random.Random(17124)`, and how
  many give p below .01. The 20-copy gate alone cannot tell a true size of .01 from one of .05 (it
  passes the latter 74% of the time). This count does not change the gate or the verdict.
* `e` and `i` apart, each Currier language, and each class within each language.
* "Strata split by section and hand": choice, T1679's strata (section x language x hand x class x
  twin x fifth), which remakes the cells, `E`, `V` and `z`, then the same permutation within
  language.
* The other reading of those words: the deciding cells, with `z` permuted only among pages of one
  section and hand (and language).
* The other reading of the permuted set: only cells that enter a product.
* `GC2a`, the whole score.

## A known weakness

A cell's `z` spreads more where the page holds more tokens (larger `V`) if the twin leans by page.
Pages with many tokens hold many for every twin, and the permutation parts them. The null may
therefore be too narrow under independent leans. The calibration and the size count measure this.

## Commands and reproducibility

Python 3.10, standard library, one process at below-normal priority (set by the script).

```
python -B -s scripts/t1712.py check
bash scripts/t1712_phase.sh calibration <dl>
bash scripts/t1712_phase.sh forecast <dl>
bash scripts/t1712_phase.sh control <dl>
bash scripts/t1712_phase.sh score <dl>
python -B -s scripts/t1712.py size IT2a <dl>
bash scripts/t1712_repeat.sh <dl> <scratch>
```

The first run uses `PYTHONHASHSEED=0`. The repeat remakes every output into `<scratch>` under seed 1,
and the calibration, control and score again under 2, 3 and 4, and compares each with `cmp`.
