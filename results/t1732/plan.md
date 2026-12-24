# T1732 plan: the shared stroke lean on words all three transcriptions read alike, aligned word by word

Issue #1338. A new test, not a recount. It asks T1729's question again. T1729 counted a line only when
all three files split it into the same number of words, and was too blind to score. Here words are
matched inside each line. No decoding: word forms and their places are counted.

Written and pushed before anything is counted. "Choice" marks a step the issue leaves open.

## What has been seen

* The issue, T1712's README (mean product 1.042 on all `IT2a` twin tokens, p = .0001) and T1729's
  plan and README.
* T1729's counts under its line rule: 2,509 consensus tokens of 5,987, 38 twin pairs, power 363 of
  1,000. It never computed the value on consensus tokens.
* Nothing has been counted under a word-level alignment.

## Inputs

As in T1729: `dl/ivtff/IT2a-n.txt` (decides), `ZL3b-n.txt` and `GC2a-n.txt` (witnesses, `GC2a`
rendered to EVA), the twin lists, T1696's cells and T1712's score as checks. `scripts/t1729.py` and
`results/t1729/alignment.json` are read too. The script stops on an unexpected SHA-256.

## Lines and words

* `IT2a`'s lines and twins are T1712's: paragraph lines with locators `@` and `+` and 4 or more
  readable words, 12 `e` and 8 `i` twins. A twin token is mid-line. Its stratum, fifth included, comes
  from `IT2a`'s line, so consensus only removes tokens.
* A witness line is the locus with the same page and line number and a paragraph type, with any
  locator. Choice: it counts as present however few words it has. T1729's loader also asked a witness
  line for 4 words.
* Words are split as the loader splits them. A word with `?` or `!` stays in its place and matches
  nothing.

## Alignment

* Choice: each witness is aligned to `IT2a` on its own, word by word. There is no three-way table.
* Cost 1 for an insertion, a deletion or a substitution, 0 for two identical words.
* Choice, for "ties broken toward the earlier position": walk the line from its first word. Among the
  moves that still reach the minimum cost, take a pair of words first, then an `IT2a` word left
  unpaired, then a witness word left unpaired.
* A token is **consensus** when its locus is in all three files and each witness pairs it with an
  identical word. It **disagrees** when the locus is in all three and it is not consensus. Tokens on
  loci a witness lacks are **unaligned**.
* A word that one file splits and another joins disagrees.

## Units and statistic (T1712's, on consensus tokens only)

* Strata: Currier language x class x twin x fifth, built from consensus tokens alone.
* Cell: a page, a class and a twin, kept with summed `V` at least 1. `z = (O - E) / sqrt(V)`.
* Statistic: the mean of `z_j z_k` over every pair of distinct twins of one class on one page, pooled.
* Null: 10,000 draws, `random.Random(1732)`, permuting each twin's `z` among its cells within one
  Currier language. A made-up manuscript gets its own null from its own `z`.
* One-sided: p = (1 + draws at or above the statistic) / 10,001, slack 1e-9.

## Gates, in order

Made-up manuscripts are T1696's `planted` on the consensus strata: labels redealt within each stratum
with each token's odds of the longer form multiplied by `exp(lean)`, keeping `N` and `K`.

1. **Positive control**: 20 copies with one lean per page and class, +.6 or -.6 by a fair coin, shared
   by every twin of the class on the page, `random.Random(17323)`. At least 18 must give p below .01.
2. **Calibration (negative control)**: 20 copies with one lean per page, class and twin, normal with
   SD .6, `random.Random(17321)`. At most 1 may give p below .01.
3. **Forecast**, from counts alone: 1,000 shared-lean copies, `random.Random(17322)`. At least 970
   must give p below .01.

The issue says calibration is scored first and the task message says the positive control is. Choice:
the control runs first. The seeds are separate, so the order changes no value, and all three gates
come before the manuscript is scored.

A missed gate is **control-failed**: nothing later is run and the manuscript is not scored. The
alignment counts and each gate are committed before the next step.

If the test can pass at all, the odds of a gate missing by chance are small: 2.1% for the control at a
power of .97, and 1.7% for calibration at a true size of .01.

## Decision

1. **control-failed**: a gate missed.
2. **supported** (the shared lean is in the ink): p < .01.
3. **refuted** (it fades on agreed readings): p > .05.
4. **mixed**: otherwise.

**undecided** (abstain): no page and class has two qualifying twins among consensus tokens. A bug, a
hash mismatch, a failed check or a difference between two runs stops the task. No bar changes after a
value is seen.

## Checks

* All tokens reproduce T1696's cells, and at score time T1712's values.
* T1729's position-wise rule, run on the lines it could align, still gives its 2,509 tokens.

## Reported, not deciding

* Lines and tokens kept per file, and tokens gained on lines whose word counts differ.
* The same statistic, with its own strata and null, on tokens that disagree, on all tokens that are
  not consensus, and on all tokens.
* `e` and `i` apart, each Currier language, and each class within each language.

## Limits known before running

* Three transcribers can share a reading habit. Agreement does not prove the ink.
* Keeping only agreed words selects. If on some pages the longer forms of all twins are disputed more
  often, the kept tokens lean shorter there, and twins share that lean.
* The forecast shows power for a lean of .6 log-odds. A refuted result would not rule out a smaller
  shared lean.
* The tie order can pair two different words where another alignment of equal cost pairs two identical
  ones. That only removes tokens.

## Commands and reproducibility

Python 3.14, standard library, one process at `nice -n 10`.

```
python3.14 -B -s scripts/t1732.py check
bash scripts/t1732_phase.sh align <dl>
bash scripts/t1732_phase.sh control <dl>
bash scripts/t1732_phase.sh calibration <dl>
bash scripts/t1732_phase.sh forecast <dl>
bash scripts/t1732_phase.sh score <dl>
bash scripts/t1732_repeat.sh <dl> <scratch>
```

The first run uses `PYTHONHASHSEED=0`. The repeat remakes every output into `<scratch>` under seeds 1
to 4 and compares each with `cmp`.
