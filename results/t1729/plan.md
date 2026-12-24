# T1729 plan: does the shared stroke lean hold on the words all three transcriptions read alike?

Issue #1335. A new test, not a recount. T1712 found that the run-length twins of one stroke lean the
same way on a page. That could be the scribe writing longer runs, or a transcriber counting strokes
differently on faint or crowded pages. Here the test is run on the tokens that `IT2a`, `ZL3b` and
`GC2a` read the same. No decoding: word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* The issue, and T1712's README: on all `IT2a` twin tokens the mean product is 1.042, p = .0001.
* T1712's and T1696's scripts, and the first five lines of `f1r` in the three files, for their format.
* Nothing about which words the three files read alike has been counted.

## Inputs

| File | Role |
|---|---|
| `dl/ivtff/IT2a-n.txt` | the tokens, their strata and labels; decides |
| `dl/ivtff/ZL3b-n.txt` | witness |
| `dl/ivtff/GC2a-n.txt` | witness, rendered to EVA with `results/t442/t442b_tables.json` |
| `results/t1679/t1639_pairs.md` | twin lists |
| `results/t1696/cells_IT2a.json` | T1696's cells, reproduced as a check of the token stream |
| `results/t1712/score_IT2a.json` | T1712's value on all tokens, reproduced as a check at score time |
| `scripts/t1712.py`, `t1696.py`, `t1679.py`, `t1663.py`, `t1600.py` | statistic, null, plants, loader |

The script stops on an unexpected SHA-256.

## Twins and lines

* `IT2a`'s twins: 12 `e` and 8 `i` (`aiiin`/`aiin` left out), the longer form as A. Choice: the list
  of the deciding file, for all three.
* Lines: `IT2a`'s paragraph lines as T1712 reads them (locators `@` and `+`, 4 or more readable
  words). A twin token is mid-line: neither the first nor the last readable word.
* A token's stratum, including its fifth of the line, is the one it has in T1712. Choice: positions
  come from `IT2a`'s line, so consensus only removes tokens.

## Alignment

* A witness line is the locus with the same page and line number and a paragraph type, with any
  locator (choice).
* Words are split as the loader splits them (`.`, `,`, `<->`, `<~>`). Every word counts for the line's
  length, unreadable ones too (choice).
* A line is **aligned** when both witnesses have the locus with the same number of words as `IT2a`.
  Other lines are left out and counted.
* A token is **consensus** when, on an aligned line, both witnesses have the same string at the same
  word position. The strings are the loader's: first reading of `[a:b]`, braces and apostrophes
  dropped. A word with `?` or `!` is unreadable and matches nothing. High-ascii codes do not match.
* A token **disagrees** when its line is aligned and a witness differs. Tokens on unaligned lines are
  neither.

## Units and statistic (T1712's, unchanged, on consensus tokens only)

* Strata: Currier language x class x twin x fifth. `N`, `K`, `E` and `V` come from consensus tokens
  alone.
* Cell: a page, a class and a twin, kept with summed `V` at least 1. `z = (O - E) / sqrt(V)`.
* Statistic: the mean of `z_j z_k` over every unordered pair of distinct twins of one class on one
  page, pooled over pages and classes.
* Null: 10,000 draws, `random.Random(1729)`. In each, the `z` of one twin in one Currier language are
  permuted among the cells of that twin and language, separately for every twin. A made-up manuscript
  gets its own null from its own `z`.
* One-sided: p = (1 + draws at or above the statistic) / 10,001, slack 1e-9.

## Gates, in order

Made-up manuscripts are T1696's `planted` on the consensus strata: labels redealt within each stratum
with each token's odds of the longer form multiplied by `exp(lean)`, keeping `N` and `K`.

1. **Calibration (negative control)**: 20 copies, one lean per page, class and twin, normal with SD
   .6, `random.Random(17291)`. At most 1 may give p below .01.
2. **Forecast**, from counts alone: 1,000 copies with one lean per page and class, +.6 or -.6 by a
   fair coin, shared by every twin of the class on the page, `random.Random(17292)`. At least 970 must
   give p below .01.
3. **Positive control**: 20 such shared-lean copies, `random.Random(17293)`. At least 18 must give p
   below .01.

A missed gate is **control-failed**: nothing later is run and the manuscript is not scored. The
alignment counts and each gate are committed before the next step.

## Decision

1. **control-failed**: a gate missed.
2. **supported** (the shared lean is in the ink): p < .01.
3. **refuted** (it fades on agreed readings): p > .05.
4. **mixed**: otherwise.

**undecided** (abstain): no page and class has two qualifying twins among consensus tokens. A bug, a
hash mismatch, a failed check or a difference between two runs stops the task. No bar changes after a
value is seen.

## Reported, not deciding

* The share of tokens kept, and alignment counts per file.
* The same statistic, with its own strata and null, on tokens that disagree, on all tokens that are
  not consensus (disagreeing or unaligned; choice), and on all tokens.
* `e` and `i` apart, each Currier language, and each class within each language.

## Limits known before running

* Three transcribers can share a reading habit. Agreement does not prove the ink.
* Keeping only agreed words selects. If on some pages the longer forms of all twins are disputed more
  often, the kept tokens lean shorter there, and twins share that lean.
* The forecast shows power for a lean of .6 log-odds. A refuted result would not rule out a smaller
  shared lean.

## Commands and reproducibility

Python 3.14, standard library, one process at `nice -n 10`.

```
python3.14 -B -s scripts/t1729.py check
bash scripts/t1729_phase.sh align <dl>
bash scripts/t1729_phase.sh calibration <dl>
bash scripts/t1729_phase.sh forecast <dl>
bash scripts/t1729_phase.sh control <dl>
bash scripts/t1729_phase.sh score <dl>
bash scripts/t1729_repeat.sh <dl> <scratch>
```

The first run uses `PYTHONHASHSEED=0`. The repeat remakes every output into `<scratch>` under seeds 1
to 4 and compares each with `cmp`.
