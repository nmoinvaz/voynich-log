# T1686 plan: does the run-length lean follow how large the page is written?

Issue #1289. A new test, not a recount. T1679 found that each page leans to longer or shorter `e` and
`i` runs with the word held fixed. A page written larger fits fewer words to a full line, and might
draw fewer minims and `e` strokes. If so, the page's run-length score tracks its words per full line.
No decoding: word forms, word counts and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1679's plan and scripts, and T1663's script. Their page score files were not read.
* T1630's plan, the first 150 lines of its script, and the first rows of its `eligible_it2a.csv`,
  `pages.tsv` and `lines.tsv`: a few pages' line, glyph and word counts.
* No relation between any run-length score and any page size.
* `scripts/t1686.py` has run only its self-test, on made-up data.

## Inputs

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `scripts/t1679.py` | twins, cells, score | `3cf0bb556dfea559be128ff9166d5c7289b672137eeceea2ba7a5392c409d6e1` |
| `scripts/t1663.py` | cells, design | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |
| `results/t1679/`, `results/t1663/` | committed cells and scores | checked in the scripts |

No solver is run. `solver/` on origin/main (88ce8ae1) builds with `cargo build --release`.

## Units

* **Page**: an IVTFF page id. Foldout panels are separate pages.
* **Run-length score**: T1679's signed page score, `sum(O - E) / sqrt(sum V)` over the page's cells,
  both classes. `O` counts the longer forms of T1639's twins among mid-line tokens. `E` and `V` come
  from the Currier language x class x twin x fifth strata. T1679's loader, twins and cell floor
  (`V` at least 1) are unchanged, and the cells must equal its committed `cells_<file>.json`.
* **Page size**: mean words per full line, by T1630's rule. A paragraph line is any `P` locus, with
  any locator flag. A full line holds no `<$>` (paragraph end) and no `<->` or `<~>` (drawing gap).
* **Word**: a token between `.` or `,`, after `<...>` markup is removed, `[a:b]` is read as `a`, and
  braces are dropped. In `IT2a` it must hold a letter or `?`, as T1630 has it. Choice: in `GC2a`,
  which T1630 does not use, any token without white space counts.
* **Scored page**: summed `V` at least 4, and at least 4 full lines. Choice: a page with no Currier
  language (`$L`) is left out, since the statistic is within language.

## Statistic

* In each Currier language, Spearman's rho between words per full line and the run-length score,
  ties taking the mean rank. A language with fewer than 3 scored pages is left out.
* Pooled: `z = sum(n atanh(rho)) / sum(n)`, `n` being the language's scored pages. Reported as
  `tanh(z)`.
* Null: 10,000 permutations of page size among the scored pages of the same Currier language and
  section (`$I`), `random.Random(1686)`.
* Two-sided p. Choice: `p = min(1, 2 min(upper, lower))`, each tail being
  `(1 + permutations at or beyond the observed) / 10,001`, with a 1e-9 slack. Holding section fixed
  can center the null away from zero, so a test on `|z|` could be off center. That reading is
  reported as `p_absolute` and does not decide.

## Planted link

Each scored page's log-odds of the longer form move by `.6 x s`, `s` being its words per full line
minus the mean, over the standard deviation. Choice: mean and deviation are over all scored pages of
the file. Pages that are not scored get no shift. Within each stratum the labels are redealt with
those odds, redrawn until the stratum's total is kept, so every stratum keeps its margins. The link
is positive: more words per line, longer runs.

## Gates, in order

1. **Sizes**: page sizes, scored pages and their summed `V`. No `O - E`. Committed first.
   `scripts/t1686_t1630check.py` compares `IT2a`'s full-line counts with T1630's committed list, and
   word totals for the pages T1630 lists in `pages.tsv`. A difference stops the task.
2. **Forecast**, from counts alone: 1,000 planted copies (choice), `random.Random(16861)`. At least
   970 must give p below .01. Else stop: **control-failed**. Committed before any page is scored.
3. **Positive control**: 20 planted copies, `random.Random(16862)`. At least 18 must give p below
   .01. Else **control-failed**, and the manuscript is not scored.
4. **Unplanted null arm**, beside the control, not deciding: 20 redeals with no shift,
   `random.Random(16863)`. The counts with p below .01 and below .05 are reported.

The forecast and the control come from one generator, so they are not two separate checks.

`GC2a` runs the same gates. A `GC2a` gate failure drops `GC2a` and leaves `IT2a` alone. An `IT2a`
failure stops both.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **supported** (the lean follows the page's size): p below .01.
3. **refuted**: p above .05.
4. **mixed**: otherwise.

The issue's rule does not use the sign. The physical story predicts a **positive** rho: larger
writing means fewer words on a line and shorter runs. A supported result with a negative rho would
follow size the other way, and the report will say so.

A bug, a hash mismatch or a difference between two runs stops the task. No bar changes after a value
is seen.

## Reported, not deciding

* The sign. Rho and p in each Currier language.
* The same rho, p and null for the `e` score and the `i` score apart, on the scored pages that have a
  cell of that class.
* The same for T1663's ch/sh, o/qo and t/k page score (its committed files), on the scored pages
  where its own summed `V` is at least 4 (choice).
* `GC2a`, the whole score.

## Limits known in advance

* Words per full line also moves with the width of the writing block, with drawings that no gap mark
  records, and with word length. It is not a measure of pen or letter size.
* Longer runs make words wider, so they push toward fewer words per line: a small mechanical pull to
  a negative rho.
* A transcriber may read runs short on a crowded page, which would look like the physical link with
  the sign reversed or not, depending on what crowds.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes, one per file.

```
python3.14 -B -s scripts/t1686.py check
bash scripts/t1686_phase.sh sizes <dl>
python3.14 -B -s scripts/t1686_t1630check.py
bash scripts/t1686_phase.sh forecast <dl>
bash scripts/t1686_phase.sh control <dl>
bash scripts/t1686_phase.sh score <dl>
bash scripts/t1686_repeat.sh <dl> <scratch>
```

Sizes, forecast, control and score are each committed before the next runs. Then all are made again
under `PYTHONHASHSEED` 0 to 4 into `<scratch>` and compared with `cmp`.
