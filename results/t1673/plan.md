# T1673 plan: does each line lean to one twin form beyond its paragraph?

Issue #1276. A new test, not a recount. T1663 found that with the word held fixed each page leans to
one twin form (`chedy` against `shedy`). A scribe writes a line in one burst, between pen lifts and
dips. If the state behind the lean is set at each burst, the lines of one paragraph lean differently
from each other. If it is set no more often than the paragraph or the page, the lines share their
paragraph's lean. No decoding: word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1663's report, which gives page-level twin values for `IT2a` and `GC2a`, and its committed files.
* The structure of the data files (that `<%>` and `<$>` mark paragraphs, that the loader drops
  paragraph-first lines whose locator is `*`).
* No line-level or paragraph-level twin count, share or `O - E` has been computed for any file.
  `scripts/t1673.py` has run only its self-test, on made-up data.

## Data

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/GC2a-n.txt` | decides | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/IT2a-n.txt` | exploratory | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `results/t1607/pairs.json` | twin lists | `8ec2d1bbddac7bff2ba4aa80d90934f56f368eb202c8717d018e8582e0c01a5b` |
| `scripts/t1600.py`, `scripts/t442_ivtff.py`, `scripts/t442_load.py`, `results/t442/t442b_tables.json` | loader and v101 to EVA | as in `results/t1663/plan.md` |
| `scripts/t1663.py` | twin index, redeal, planted deal, quantile and p | imported, not edited |

`GC2a` is Claston's v101 alphabet, rendered to EVA with the committed T442b table, as T1607 does.

## Units

* Lines: T1663's loader, which is T1607's `t1600.load`, unchanged: `P*` loci with locators `@` and `+`,
  words with `?` or `!` dropped, lines of 4 or more words kept. It is called once per `P` locus, so
  each kept line keeps its locus. The script stops unless the lines joined equal one call on the whole
  file. This keeps T1607's mid-line convention: paragraph-first (`*`) and last (`=`) lines are not
  read, except a page's first line (`@`).
* Paragraph (choice): the issue does not define one. A new paragraph starts at a page's first `P`
  locus, at a `P` locus that holds `<%>` (after `<!...>` comments are stripped), and at the locus after
  one that holds `<$>`. All `P` loci of any locator are used for this, including those the loader
  drops. A paragraph never spans pages.
* A paragraph enters if it has **3 or more kept lines** (choice: the issue says "at least 3 lines";
  lines dropped by the loader do not count, as they hold no token).
* Token: a mid-line word (not first or last of its line) that is a side of a twin, as T1663. Twin
  lists: the `GC2a` lists in `results/t1607/pairs.json` (19 ch/sh, 23 o/qo, 25 t/k) for both files, as
  T1663. A is the first word (ch, o or t), B the second (sh, qo or k). A word in two lists counts once
  in each pair.
* Fifth of the line: `5 i // (n - 1)` for word `i` (from 0) of an `n` word line, as T1663.
* **Stratum**: Currier language x pair x twin x fifth x **paragraph** (T1663's strata plus the
  paragraph). The paragraph's own lean and the drift by fifth are held.
* **Cell**: a kept line and a pair.

## Statistic

* For a cell, over the strata of its tokens: `O` is the number of A tokens, `E` the sum of `n K / N`,
  `V` the sum of `n (N - n) K (N - K) / (N^2 (N - 1))`, for `n` tokens of the line among the `N` of the
  stratum, `K` of them A. Exact fractions.
* A cell enters if `V` is at least 1/2. `z = (O - E) / sqrt(V)`. The statistic is the mean of `z^2`
  over the cells.
* Null: 10,000 permutations of the A and B labels within each stratum, `random.Random(1673)`, one
  generator per file. p = (1 + permutations at or above the observed) / 10,001, with a 1e-9 slack. The
  99th percentile is the 9,900th smallest. A stratum with all labels equal, or one token, does not vary
  and is left out of the permutation (it adds nothing to `O - E` or `V`).
* The per-cell token counts and `V` (`cells_<file>.json`) are committed before any `O - E` of the
  manuscript is computed. The file holds no `E`, `K` or `O`.

## Planted copies

T1663's planted deal, with lines in place of pages: the copy keeps every stratum's `N` and `K`; each
**line** draws one sign by a fair coin, used for all its pairs; within a stratum the A labels are
redealt with each token's odds multiplied by `exp(.4 x sign)` (one Bernoulli per token, redrawn until
the total is `K`: Fisher's noncentral hypergeometric). Choice: the issue says "random sign per line",
read as one sign per line, not per cell. Every line with a twin token draws a sign.

## Gates, in order

1. **Forecast**, from counts alone: 1,000 planted copies, `random.Random(16731)`. At least 970 must
   exceed the null 99th percentile. Else stop: **control-failed**. Committed before any line is scored.
2. **Positive control**: 20 planted copies, `random.Random(16732)` (choice: the issue gives no seed).
   At least 18 must exceed the null 99th percentile. Else **control-failed**, and the manuscript is not
   scored.
3. **Unplanted arm** (not deciding): 20 permuted copies with no plant, `random.Random(16733)` (choice),
   scored beside the control. Reported: how many exceed the null 99th percentile (about 0.2 expected)
   and their mean (1 expected). It checks the centering of the statistic. A count of 3 or more is
   flagged in the README as a miscentered statistic. It does not change the verdict.

`GC2a` decides, so a `GC2a` gate failure ends the scored part, and `IT2a` is then not scored. An `IT2a`
gate failure drops only `IT2a`.

## Decision, from `GC2a` only

1. **control-failed**: a `GC2a` gate missed.
2. **undecided**: fewer than 50 cells enter the `GC2a` statistic (choice: the abstain rule; the
   statistic over so few cells has no power to speak of).
3. **supported** (each line leans beyond its paragraph): p < .01.
4. **refuted** (lines share their paragraph's lean): p > .05.
5. **mixed**: otherwise.

A bug, a hash mismatch or a difference between two runs stops the task. No bar changes after a value
is seen.

## Reported, not deciding

* The statistic and p for each pair, each Currier language, first lines against later lines (choice:
  "first" is the first kept line of the paragraph, since the loader drops most raw paragraph-first
  lines), from the same permutations.
* Lag-1 correlation of line z within paragraphs (choice): Pearson r over pairs of cells with the same
  paragraph and pair on consecutive kept lines, both with V at least 1/2. Its null comes from the same
  permutations. It sits below 0 under the null, since labels within a stratum are drawn without
  replacement, so it is judged against the null, with p for the upper tail (a shared lean) and the
  lower tail.
* All of it for `IT2a`.

## What the statistic cannot tell apart

* A lean of one line from a word repeated within that line in one form.
* Held strata are small: many have two to four tokens. The statistic has power only where a paragraph
  has several tokens of one twin and fifth. The forecast measures this on the actual counts.
* The pairs share words. The null permutes each pair on its own, so its spread for the pooled value
  may be too narrow. Per-pair values are free of this.
* A line state from a neighbor-word rule: the null does not hold the neighbors (T1669).
* The paragraph-first line, which the loader leaves out, may be where a lean resets (T1642, T1659).

## Commands and reproducibility

Python 3.10, standard library, one process, below-normal priority set inside the script.

```
py -3.10 -B -s scripts/t1673.py check
bash scripts/t1673_phase.sh cells    DL GC2a IT2a
bash scripts/t1673_phase.sh forecast DL GC2a
bash scripts/t1673_phase.sh control  DL GC2a
bash scripts/t1673_phase.sh forecast DL IT2a      (only if the GC2a control passed)
bash scripts/t1673_phase.sh control  DL IT2a
bash scripts/t1673_phase.sh score    DL GC2a IT2a
bash scripts/t1673_repeat.sh DL <scratch> [HASHSEED]
```

Each of cells, forecast, control and score is committed before the next runs. The code has no set
iteration, so no value should depend on hash seed. Then every output is made again into `<scratch>` and
compared with `cmp`, once with the default hash seed and once with `PYTHONHASHSEED` 0, if time allows
at least that. If a value differs between hash seeds, 0 to 4 are all run and the spread reported.
