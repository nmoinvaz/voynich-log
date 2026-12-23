# T1679 plan: do the e-run and i-run lengths lean by page too?

Issue #1282. A new test, not a recount. T1663 found that each page leans to one form of the ch/sh,
o/qo and t/k twins with the word held fixed. This asks the same of the run lengths (`chedy` against
`cheedy`, `dain` against `daiin`). If the page's state is a general habit of the pen, they should lean
too. If it belongs to the three glyph choices, they should not. No decoding: word forms and their
places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1639's twin lists with their pooled mid-line token counts ([t1639_pairs.md](t1639_pairs.md), a copy
  of `results/t1639/pairs.md` at d3ba755f).
* T1663's plan, script and report, including its per-group values. Its score files hold a z per page
  and pair. They were hashed, not read.
* Nothing per page or per line position about run lengths. The T1639 and T1653 drift values were not
  read. T412d is known from the issue's summary of it.
* `scripts/t1679.py` has run only its self-test, on made-up data and the twin lists.

## Inputs

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t1679/t1639_pairs.md` | twin lists | `c22b414953c67770a0806f0d3918ec9fdd47e8c6539683c5f8999442ee2a315e` |
| `scripts/t1663.py` | cells, z, null, plant | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |
| `results/t1663/score_*.json`, `cells_*.json` | T1663's page scores | checked in the script |

No solver is run. `solver/` on origin/main is at 73d38a1c.

## Units

* Loader: T1663's `read_pages`, which is T1607's loader called page by page: `P*` loci with locators
  `@` and `+`, words with `?` or `!` dropped, lines with 4 or more words. `GC2a` is rendered to EVA
  with the T442b table. `IT2a` is read as written.
* A page is an IVTFF page id. Foldout panels are separate pages.
* Token: a mid-line word (not first or last of its line) that is a side of a twin.
* Twins: T1639's list for the same file. The longer form is the A form. Choice: the issue names
  T1639's twins; each file uses its own list (they differ in one `i` twin).
* Choice: `aiiin`/`aiin` is left out of both files. `aiin` is also the longer side of `aiin`/`ain`, and
  one token cannot be A in one twin and B in another within one class. `aiin`/`ain` is kept because its
  rarer side has more tokens (74 against 39 in `IT2a`, 157 against 52 in `GC2a`). That leaves 12 `e`
  and 8 `i` twins per file. No word is then in two twins, so the classes share no token.
* The script stops unless the pooled mid-line count of every listed word equals T1639's.
* Fifth of the line: `5 i // (n - 1)` for word `i` (from 0) of an `n` word line.
* Stratum: Currier language (`$L`, a missing value being `?`) x class x twin x fifth.

## Statistic

* Cell: a page and a class (`e` or `i`). Over the strata of the cell's tokens, `O` is the number of
  longer forms, `E` the sum of `n K / N` and `V` the sum of `n (N - n) K (N - K) / (N^2 (N - 1))`.
* A cell enters with `V` at least 1, as the issue fixes (T1663 used 2).
* `z = (O - E) / sqrt(V)`. The statistic is the mean of `z^2` over the cells, both classes together.
* Null: 10,000 permutations of the labels within each stratum, `random.Random(1679)`, one generator per
  file. p = (1 + permutations at or above the observed) / 10,001, with a 1e-9 slack. The 99th
  percentile is the 9,900th smallest.
* Token counts and `V` per cell are committed (`cells_<file>.json`) before any `O - E` of the
  manuscript is computed. The file holds no `E`, `K` or `O`.

## Planted copies

T1663's `planted` with the shift set to .6: each page draws one sign by a fair coin, used for both its
classes. Within a stratum the labels are redealt with each token's odds of the longer form multiplied
by `exp(.6 x sign)`, redrawn until the total is `K`. So every stratum keeps its `N` and `K`.

## Gates, in order

1. **Forecast**, from counts alone: 1,000 planted copies (choice, as T1663), `random.Random(16791)`.
   At least 970 must exceed the null 99th percentile. Else stop: **control-failed**. Committed before
   any page is scored.
2. **Positive control**: 20 planted copies, `random.Random(16792)` (choice). At least 18 must exceed
   the null 99th percentile. Else **control-failed**, and the manuscript is not scored.
3. **Unplanted null arm**, beside the control, not deciding: 20 redeals, `random.Random(16793)`
   (choice). The count above the null 99th percentile is reported.

The planted copies test the scoring code and the power for a lean of this shape and size. A forecast
and control from one generator are not two separate checks.

`GC2a` runs the same gates. A `GC2a` gate failure drops `GC2a` from the score and leaves `IT2a` alone.
An `IT2a` failure stops both.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **supported** (run lengths lean by page): p < .01.
3. **refuted**: p > .05.
4. **mixed**: otherwise.

The verdict is the pooled statistic's. A bug, a hash mismatch or a difference between two runs stops
the task. No bar changes after a value is seen.

## Reported, not deciding

* The statistic and p for `e` and `i` apart, for each Currier language, and for each class within each
  language, from the same permutations.
* The Spearman correlation across pages of the run-length page score with T1663's pooled page score
  from the same file. Choice: a page score is the mean `z^2` of the page's cells. Also reported: the
  signed score, the sum of `O - E` over the root of the sum of `V`, which asks whether a page that
  leans to ch, o and t also leans to the longer run. Both for both classes and each alone, over all
  pages and within each language. Mean `z^2` rises with page size when a lean is real, so two
  unrelated leans can correlate in it. No significance is computed.
* The same statistic with strata also split by section (`$I`) and hand (`$H`), with its own 10,000
  permutations, as T1663 added. Run lengths may follow section or hand, and the deciding strata hold
  only Currier language. If this reading loses the lean, the lean may be a section or hand habit.
* `GC2a`, the whole score.

## What the statistic cannot tell apart

* A scribe's habit from a transcriber's. A run of `e` or of `i` strokes is counted by eye, and a
  faint or crowded page may be read short or long. Two transcriptions of the same ink do not rule
  that out.
* A lean that lasts a page from one that lasts a few lines.
* A state through a sitting from another page property: section, hand, layout or neighboring words.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes, one per file.

```
python3.14 -B -s scripts/t1679.py check
bash scripts/t1679_phase.sh cells <dl>
bash scripts/t1679_phase.sh forecast <dl>
bash scripts/t1679_phase.sh control <dl>
bash scripts/t1679_phase.sh score <dl>
bash scripts/t1679_repeat.sh <dl> <scratch>
```

Each of cells, forecast, control and score is committed before the next runs. Then all are made again
under `PYTHONHASHSEED` 0 to 4 into `<scratch>` and compared with `cmp`.
