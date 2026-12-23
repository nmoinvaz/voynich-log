# T1696 plan: do the run-length twins of one stroke lean together on a page?

Issue #1299. A new test, not a recount. T1679 found that each page leans to the longer or shorter
run of a twin with the word held fixed. It pooled each page's twins, so whether they agree with each
other was not computed. A stroke-count habit of the hand predicts that they do: a page that writes
`cheedy` over `chedy` also writes `sheedy` over `shedy`. Words chosen by the page's subject predict
that each twin leans on its own. No decoding: word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* The issue, T1679's plan and `scripts/t1679.py`, `scripts/t1663.py` and their shell scripts.
* No T1679 result file or report has been opened. Its cells files were hashed, not read. The runner
  read `t1663.py`, `t1600.py` and `t442_ivtff.py` in earlier work.
* `scripts/t1696.py` has run only its self-test, on made-up data and T1679's self-test.

## Inputs

| File | Role |
|---|---|
| `dl/ivtff/IT2a-n.txt` | decides |
| `dl/ivtff/GC2a-n.txt` | exploratory |
| `results/t1679/t1639_pairs.md` | twin lists |
| `results/t1679/cells_*.json` | T1679's cells, reproduced as a check |
| `scripts/t1679.py`, `t1663.py` | loader, strata, null |

The scripts stop on a SHA-256 other than the one they name.

## Units

* Loader, pages, tokens, twins and strata are T1679's, unchanged: mid-line words, `GC2a` rendered to
  EVA, 12 `e` and 8 `i` twins per file (`aiiin`/`aiin` left out), the longer form as A. A stratum is
  Currier language x class x twin x fifth of the line.
* The run stops unless T1679's committed cells file and its strata margins are reproduced.
* Cell: a page, a class and a twin. `O` is the number of longer forms, `E` and `V` the
  hypergeometric mean and variance summed over the twin's strata. A cell enters with `V` at least 1.
  `z = (O - E) / sqrt(V)`.
* `cells_<file>.json` lists the twins per page and class with their tokens and summed `V`, and the
  number of products. It holds no `E`, `K` or `O`.

## Statistic

* For each page and class with two or more cells, the products `z_j z_k` over its unordered pairs of
  distinct twins. The statistic is the mean of all products. Choice: every product has the same
  weight, so a page with many twins counts for more.
* Reported, not deciding: the other reading, the mean over page and class of each one's mean product.
* Null: 10,000 permutations of the form labels within each stratum, `random.Random(1696)`, one
  generator per file. One-sided, p = (1 + permutations at or above the observed) / 10,001, with a
  1e-9 slack.

## Made-up manuscripts

Within each stratum the labels are redealt with each token's odds of the longer form multiplied by
`exp(lean)`, redrawn until the total is `K`. So every stratum keeps its `N` and `K`. To keep the
redraws quick, all odds in a stratum are first scaled by one common factor that centers the total on
`K`. The distribution given the total does not change.

* Shared plant: one lean per page and class, added to every twin of the class on the page. Choice:
  the lean is normal with mean 0 and SD .6 log-odds.
* Independent plant: one such lean per page, class and twin.
* Unplanted: a plain redeal, no lean.

## Gates, in order

1. **Forecast**, from counts alone: 1,000 shared-plant copies (choice), `random.Random(16961)`. At
   least 970 must give p below .01 against the file's null. Else stop: **control-failed**.
   * If it fails, the SD that would give 97% is the smallest value of .65, .70, ..., 3.00 that
     reaches 970 under the same seed, found by bisection (choice).
   * Reported, not deciding: the same count with each lean +.6 or -.6 by a fair coin, as T1679
     planted, `random.Random(16965)`. It is the other reading of "SD .6".
2. **Positive control**: 20 shared-plant copies, `random.Random(16962)` (choice). At least 18 must
   give p below .01. Else **control-failed**, and the manuscript is not scored.
3. Beside the control, not deciding: 20 unplanted copies (`random.Random(16963)`) and 20
   independent-plant copies (`random.Random(16964)`).

The cells and the forecast are committed before any `z` of the manuscript is computed, and the
control before the score. The copies test the scoring code and the power for a lean of this shape
and size. A forecast and control from one generator are not two separate checks.

`GC2a` runs the same gates. A `GC2a` gate failure drops `GC2a` from the score and leaves `IT2a`
alone. An `IT2a` failure stops both.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **supported** (a stroke-count habit of the hand): p < .01.
3. **refuted** (each twin leans on its own): p > .05.
4. **mixed**: otherwise.

**undecided** (abstain): no page and class has two qualifying twins. A bug, a hash mismatch or a
difference between two runs stops the task. No bar changes after a value is seen.

## Reported, not deciding

* `e` and `i` apart, each Currier language, and each class within each language, from the same
  permutations.
* `GC2a`, the whole score.

## Limits of the statistic

* A shared lean can come from anything that differs between pages and is not in the strata: section,
  hand, layout, neighboring words, or how a transcriber counted strokes on a faint or crowded page.
* A p above .05 with a passed forecast says a shared lean of SD .6 is unlikely. It does not rule out
  a smaller one.

## Commands and reproducibility

Python 3.10, standard library, one process at below-normal priority (set by the script).

```
python -B -s scripts/t1696.py check
bash scripts/t1696_phase.sh cells <dl>
bash scripts/t1696_phase.sh forecast <dl>
bash scripts/t1696_phase.sh control <dl>
bash scripts/t1696_phase.sh score <dl>
bash scripts/t1696_repeat.sh <dl> <scratch>
```

The first run uses `PYTHONHASHSEED=0`. The repeat remakes every output under 0 to 4 into
`<scratch>` and compares each with `cmp`.
