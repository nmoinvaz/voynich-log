# T1663 plan: with the word held fixed, does each page lean to one twin form?

Issue #1266. A new test, not a recount. T1632 found that the vowel after ch/sh varies from page to
page, but page vocabulary could make that. Twin words such as `chedy` and `shedy` differ only in the
ch/sh choice, so a page lean among twins cannot come from which words a page uses. No decoding: word
forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1607's committed twin lists, with their pooled mid-line token counts.
* T1632's plan and report. The author of this plan also recounted T1632 (T1649) and so knows its
  per-page vowel values. The deciding statistic does not use them.
* Nothing from `IT2a`. No per-page twin count or share has been computed for any file.
* `scripts/t1663.py` has run only its self-test, on made-up data.

## Data

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t1607/pairs.json` | twin lists | `8ec2d1bbddac7bff2ba4aa80d90934f56f368eb202c8717d018e8582e0c01a5b` |
| `scripts/t1600.py` | T1607's loader | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |
| `scripts/t442_ivtff.py` | token reader | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | v101 table | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `results/t442/t442b_tables.json` | v101 to EVA | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |

## Units

* Loader: `t1600.load`, T1607's loader, unchanged: `P*` loci with locators `@` and `+`, words with `?`
  or `!` dropped, lines with 4 or more words kept. It is called once per page so that each token keeps
  its page. The script stops unless the pages' lines joined equal one call on the whole file. `IT2a`
  is read as written. `GC2a` is rendered to EVA with the T442b table.
* A page is an IVTFF page id. Foldout panels are separate pages.
* Token: a mid-line word (not first or last of its line) that is a side of a twin. Choice: T1607
  defines rightwardness for mid-line words only, so line-first and line-last words are left out.
* Fifth of the line: `5 i // (n - 1)` for word `i` (from 0) of an `n` word line, T1607's
  rightwardness `i / (n - 1)` cut in five.
* Twins: the **`GC2a` lists of `results/t1607/pairs.json`** for both files: 19 ch/sh, 23 o/qo and 25
  t/k. Choice: the issue says "T1607's committed lists". There is none for `IT2a`, and `GC2a`'s are
  T1607's deciding lists. A is the first word of each twin (ch, o or t), B the second (sh, qo or k).
* A word in two lists, such as `chckhy` (ch/sh and t/k), counts once in each pair.
* Stratum: Currier language (`$L`, a missing value being `?`) x pair x twin x fifth.

## Statistic

* Cell: a page and a pair. Over the strata of the cell's tokens, `O` is the number of A tokens,
  `E` the sum of `n K / N` and `V` the sum of `n (N - n) K (N - K) / (N^2 (N - 1))`, for `n` tokens of
  the page among the `N` of the stratum, `K` of them A.
* A cell enters with `V` at least 2, compared as exact fractions.
* `z = (O - E) / sqrt(V)`. The statistic is the mean of `z^2` over the cells.
* Null: 10,000 permutations of the A and B labels within each stratum, `random.Random(1663)`, one
  generator per file. p = (1 + permutations at or above the observed) / 10,001, with a 1e-9 slack. The
  99th percentile is the 9,900th smallest.
* The per-cell token counts and `V` are committed (`cells_<file>.json`) before any `O - E` of the
  manuscript is computed. The file holds no `E`, `K` or `O`: a one-page stratum's margin is that
  page's share (T1632's lesson).

## Planted copies

The copy keeps every stratum's `N` and `K`. Each page draws one sign, plus or minus, by a fair coin,
used for all its pairs. Within a stratum the A labels are redealt with the odds of each token
multiplied by `exp(.4 x sign)`: one Bernoulli per token, redrawn until the total is `K`. That is
Fisher's noncentral hypergeometric, so it is a permutation with the log-odds shift. Choice: the issue
says "random sign per page", read as one sign per page, not per cell.

## Gates, in order

1. **Forecast**, from counts alone: 1,000 planted copies, `random.Random(16631)`. At least 970 must
   exceed the null 99th percentile. Else stop: **control-failed**. Choice: the issue gives no number
   of copies. Committed before any page is scored.
2. **Positive control**: 20 planted copies, `random.Random(16632)` (choice). At least 18 must exceed
   the null 99th percentile. Else **control-failed**, and the manuscript is not scored.

The positive control draws from the forecast's generator. It tests the scoring code on new draws, not
a second model of a lean. There is no negative arm: the issue fixes one arm, and the permutation null
is the unplanted distribution.

`GC2a` runs the same two gates. A `GC2a` gate failure drops `GC2a` from the score and leaves `IT2a`
alone. An `IT2a` failure stops both.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **supported** (each page leans, the word held fixed): p < .01.
3. **refuted**: p > .05.
4. **mixed**: otherwise.

A bug, a hash mismatch or a difference between two runs stops the task. No bar changes after a value
is seen.

## Reported, not deciding

* The statistic and p for each pair and each Currier language, from the same permutations.
* Spearman correlation across pages of the ch/sh `z` with T1632's per-page vowel deviation. T1632
  stores no such value. Choice: recompute it from `GC2a` with T1632's rules (`P*` loci, `(?:ch|sh)` +
  `[eoay]`, pages with 20 or more, strata `$I`, `$L`, `$H` with 2 or more pages) as the page's e share
  minus its stratum's. Also `|z|` against the page's total variation distance from its stratum's vowel
  mix. The script stops unless it finds T1632's 182 pages.
* Choice, added here: the same statistic with strata also split by section (`$I`) and hand (`$H`), with
  its own 10,000 permutations. The rule holds only Currier language, so a section or hand preference
  inside one language would count as a page lean. This reading shows how much of the result that is.
* `GC2a`, the whole score.

## What the statistic cannot tell apart

* A lean that lasts a page from one that lasts a few lines: a word repeated in one line with the same
  form raises `z^2`.
* A state through a sitting from any other page property, such as section, hand or paragraph layout.
  Paragraph-first lines are not held apart, and they may favor one gallows.
* The pairs share words. The null permutes each pair on its own, so it does not keep the link between
  a page's t/k cell and its ch/sh or o/qo cell. The mean of `z^2` keeps its null expectation, but its
  null spread may be too narrow. The per-pair values are free of this. `cells_<file>.json` counts the
  shared tokens.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes, one per file.

```
python3.14 -B -s scripts/t1663.py check
python3.14 -B -s scripts/t1663.py cells    <file> <dl>
python3.14 -B -s scripts/t1663.py forecast <file> <dl>
python3.14 -B -s scripts/t1663.py control  <file> <dl>
python3.14 -B -s scripts/t1663.py score    <file> <dl>
bash scripts/t1663_repeat.sh <dl> <scratch>
```

Each of cells, forecast, control and score is committed before the next runs. Then all are made again
under `PYTHONHASHSEED` 0 to 4 into `<scratch>` and compared with `cmp`.
