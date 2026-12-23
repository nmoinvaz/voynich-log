# T1681 plan: does each line lean to one twin form beyond its paragraph, with coarser strata?

Issue #1284. A new test, not a recount. T1673 could not decide because strata of paragraph x language x
pair x twin x fifth left 72 informative line cells (2.2% of 13,925 tokens). This plan uses strata of
paragraph x pair x twin x line-position third and a per-line score with no V cutoff. The scribe question is
unchanged: a state set at each writing burst, against one set no more often than the paragraph. No
decoding: word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1673's plan, code and report (same loader, paragraphs, twin lists), including its group counts for the
  finer strata (587 strata that vary, 72 cells at V of .5 or more). Those counts do not apply to these strata.
* No count, cell, `O - E`, share or line score has been computed with this plan's strata for any file.
  `scripts/t1681_lean.py` has run only its self-test, on made-up data.

## Data

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/GC2a-n.txt` | decides | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/IT2a-n.txt` | exploratory | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `results/t1607/pairs.json` | twin lists | `8ec2d1bbddac7bff2ba4aa80d90934f56f368eb202c8717d018e8582e0c01a5b` |
| `scripts/t1600.py`, `scripts/t442_ivtff.py`, `scripts/t442_load.py`, `results/t442/t442b_tables.json` | loader and v101 to EVA | as in `results/t1663/plan.md` |
| `scripts/t1663.py`, `scripts/t1673.py` | twin index, null deal, quantile and p; paragraph reader | imported, not edited |

`GC2a` is rendered to EVA with the T442b table, as T1607 does. Digests are of the LF text, since a Windows
checkout holds CRLF (T1673's fix, imported).

## Units

* Lines and paragraphs: exactly T1673's reader (`t1673.read_paragraphs`). T1607's loader (`t1600.load`) is
  called once per `P` locus, so each kept line (4 or more words, `?`/`!` words dropped, locators `@` and
  `+`) keeps its locus. A new paragraph starts at a page's first `P` locus, at a `P` locus holding `<%>`
  (comments stripped) and at the locus after one holding `<$>`. A paragraph never spans pages. It enters
  with **3 or more kept lines** (choice: the issue does not say; kept from T1673 so that its loader and
  counts carry over).
* Token: a mid-line word (not first or last of its line) that is a side of a twin, as T1663. Twin lists:
  the `GC2a` lists of `results/t1607/pairs.json` for both files (19 ch/sh, 23 o/qo, 25 t/k). A is the
  first word of each twin (ch, o, t), B the second. A word in two lists counts once in each pair.
* Line-position third: `3 i // (n - 1)` for word `i` (from 0) of an `n` word line (choice: "rightwardness
  in 3 equal bins", cut like T1663's fifths; mid-line words give 0, 1 or 2).
* **Stratum**: paragraph x pair x twin x third. Language is not in it (a paragraph has one language, the
  one of its page). A stratum with all labels equal, or one token, cannot vary and is left out.
* **Cell**: a kept line and a pair.

## Statistic

* For a cell, over the strata of its tokens: `O` is the number of A tokens, `E` the sum of `n K / N`, `V`
  the sum of `n (N - n) K (N - K) / (N^2 (N - 1))`, for `n` tokens of the line among the `N` of the stratum,
  `K` of them A. Exact fractions. Only strata that vary enter `O`, `E` and `V`.
* Cells with `V` above 0 enter. There is no other cutoff. A line is scored if one of its cells enters.
* Per-line score (choice, the issue's "sum over pairs of (O minus E) squared"): `s = sum over the line's
  pairs of (O - E)^2, divided by the sum over its pairs of V`. The square is taken per pair, then summed,
  so pairs that lean opposite ways do not cancel.
* **Statistic: the V-weighted mean of the line scores**, weight the line's summed V. This equals the sum of
  `(O - E)^2` over all cells divided by the sum of `V` over all cells. Under the null its expectation is 1.
* Null: 10,000 permutations of the A and B labels within each stratum (across the paragraph's lines),
  `random.Random(1681)`, one generator per file. p = (1 + permutations at or above the observed) / 10,001,
  with a 1e-9 slack. The 99th percentile is the 9,900th smallest.
* `cells_<file>.json` (per-cell token counts and V, the counts of lines, cells, strata and tokens) is
  committed before any `O - E` of the manuscript is computed. The file holds no `E` or `O`.

## Planted copies

Per line, one sign by a fair coin, used for all its pairs (choice: "random sign per line", read as one sign
per line, as in T1673). Every line that holds a token of a stratum that varies draws a sign. Within each
stratum, the A labels are redealt with each token's odds multiplied by `exp(.6 x sign)` (one Bernoulli per
token, redrawn until the total is `K`: Fisher's noncentral hypergeometric). Stratum margins are kept.

## Gates, in order

1. **Forecast**, from counts alone: 1,000 planted copies of +-.6 log-odds, `random.Random(16811)`. At
   least 970 (97%) must exceed the null 99th percentile. Else stop: **control-failed**. Committed before
   any line is scored.
2. **Plant size** (reported, not deciding), from counts alone, in the same phase: 300 planted copies at
   each shift of 0.2, 0.4, 0.6, 0.8, 1.0, 1.25, 1.5, 2.0, 2.5 and 3.0, `random.Random(16814 + k)` for the
   k-th shift. The size that gives 97% is the smallest on this grid with at least 291 of 300 above the
   null 99th percentile (choice: a grid, not a bisection, to keep the run fixed). If none does, ">3.0".
3. **Positive control**, scored before the manuscript, one arm: 20 planted copies at +-.6,
   `random.Random(16812)` (choice: the issue gives no seed). At least 18 must exceed the null 99th
   percentile, else **control-failed** and the manuscript is not scored.
4. **Unplanted arm** (not deciding): 20 permuted copies with no plant, `random.Random(16813)` (choice),
   scored beside the control. Reported: how many exceed the null 99th percentile (about 0.2 expected) and
   their mean (1 expected). A count of 3 or more is flagged as a miscentered statistic. It does not change
   the verdict.

`GC2a` decides, so a `GC2a` gate failure ends the scored part, and `IT2a` is then not scored. An `IT2a`
gate failure drops only `IT2a`.

## Decision, from `GC2a` only

1. **control-failed**: a `GC2a` gate missed (the forecast or the control).
2. **undecided** (abstain): fewer than 500 lines have a cell that enters the `GC2a` statistic (choice, fixed
   before any count). Also undecided if a run differs from its repeat, or if a bug or a hash mismatch
   stops the scored part.
3. **supported** (each line leans beyond its paragraph): p < .01.
4. **refuted** (lines share their paragraph's lean): p > .05.
5. **mixed**: otherwise.

No bar changes after a value is seen.

## Reported, not deciding

* The statistic and p for each pair, each Currier language, first lines against later lines ("first" is
  the first kept line of its paragraph, since the loader drops most raw paragraph-first lines), from the
  same permutations. Each is the sum of `(O - E)^2` over its cells divided by their `V`.
* Lag-1 correlation of line scores within paragraphs: Pearson r over pairs of scored lines that are
  consecutive kept lines of one paragraph. Its null is from the same permutations, with p for both tails.
  The null sits slightly below 0, since labels within a stratum are drawn without replacement.
* All of it for `IT2a`. The plant size that gives 97% for each file whose forecast ran.

## What the statistic cannot tell apart

* Dilution: a cell whose tokens sit in one stratum of one token has `(O - E)^2` that cannot reveal a lean
  (for `K/N` of 1/2 it equals `V` every time), yet its `V` enters the denominator. Only a line with
  several tokens of one pair across strata, leaning the same way, adds signal. The forecast measures this
  on the actual counts, which is what it is for.
* A lean of one line from a word repeated within that line in one form.
* Strata are paragraph x twin x third, so a paragraph that uses one twin in one third has N of 1 and
  adds nothing. The thirds still hold the drift along the line, but coarsely: a lean that is a
  within-third drift is not held.
* The pairs share words. The null permutes each pair on its own, so its spread for the pooled value may be
  too narrow. Per-pair values are free of this.
* A line state from a neighbor-word rule: the null does not hold the neighbors (T1669).
* The paragraph-first line, which the loader mostly leaves out, may be where a lean resets (T1642, T1659).

## Commands and reproducibility

Python 3.10, standard library, one process, below-normal priority set inside the script.

```
py -3.10 -B -s scripts/t1681_lean.py check
bash scripts/t1681_phase.sh cells    DL GC2a IT2a
bash scripts/t1681_phase.sh forecast DL GC2a
bash scripts/t1681_phase.sh control  DL GC2a
bash scripts/t1681_phase.sh score    DL GC2a
bash scripts/t1681_phase.sh forecast DL IT2a      (only if the GC2a control passed)
bash scripts/t1681_phase.sh control  DL IT2a
bash scripts/t1681_phase.sh score    DL IT2a
bash scripts/t1681_repeat.sh DL <scratch> [HASHSEED]
```

`DL` is `../../voynich-log/dl`. Each of cells, forecast, control and score is committed before the next
runs. The code has no set iteration, so no value should depend on hash seed. Every output is then made
again into `<scratch>` and compared with `cmp`, once with the default hash seed and once under
`PYTHONHASHSEED` 0, and 1 to 4 if a value differs, with the spread reported.
