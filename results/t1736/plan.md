# T1736 plan: do medieval scribes lean by page, with each page's twins pooled into one cell?

Issue #1342. A new test, not a recount. It is T1731 (#1337) with one cell per page instead of page by
twin. Only real manuscripts are counted. Nothing is decoded.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1616's report (abbreviation by line position) and T1663's (IT2a mean `z^2` 3.54).
* T1731's counts: twin lists, token counts and every page by twin cell's `V` for all 38 manuscripts.
* T1731's post hoc forecast with pooled page cells, from counts alone: 6 manuscripts qualified (H1,
  H11, H12, H13, H5, and H4 exactly at the bar), all Middle Dutch. It used other seeds and other strata
  than this plan, so H4 may go either way.
* A T1731 check that printed each form's total per manuscript for H1, H3, H7 and H13.
* No `z` of any manuscript, and no count of either form on any page.

## Data

As T1731: the files of `results/t1616/SHA256SUMS` under `~/Source/voynich-log/dl`, checked by the
loader on every run. No IVTFF file is read. The Voynich's 3.54 is quoted from
`results/t1663/score_IT2a.json`.

| Reused file | SHA-256 |
|---|---|
| `scripts/t1731.py` | `e6b1fa1a1eaea51a0362cb6f468acc0057e604096e94abc4edd33008565eb3b6` |
| `scripts/t1731_load.py` | `178b61cefb55d442f6027544ca33be233254cff4f5a1029e66dc08b029847373` |
| `scripts/t1663.py` | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |
| `scripts/t1616_load.py` | `af3251f0f4754e93714f0b47597dd0eba4ddc36b23d5ddb4bd7e5ddfadcc58db` |
| `scripts/t1616_marks.py` | `2e748b5486cefc0c1bed993af49afb431e1ab11ca524325e18234e080f425fb1` |
| `results/t1731/counts.json` | `25e5d354659d0179d060247bbc8ece97ff850e7cf3ae26e1e3e6ea0dd9e5d8a9` |

## Units

`scripts/t1736.py` imports T1731's script and replaces its cell, seeds and score step.

* Manuscripts, pages, lines, words and expansions: `t1731_load.py`, unchanged.
* Token: a mid-line word of a line with 4 or more words, as T1731.
* Twin: a word with at least 5 mid-line tokens of each form in the manuscript. A is the abbreviated
  form. The counts step stops unless every twin list equals T1731's.
* **Cell: one page, all its twins pooled.**
* **Stratum: the twin** (the issue: "each twin's own share", "within each twin across pages"). T1731's
  strata were twin by fifth of the line. The assignment message says only the cell and the seed change.
  The two differ, so the issue's wording decides, and T1731's strata are reported beside it.

## Statistic and null

* Per page: `O` abbreviated twin tokens, `E` the sum over its tokens of each twin's share, `V` the sum
  of the hypergeometric variances. `z = (O - E) / sqrt(V)`.
* **Choice**: a page enters with `V` at least 2, T1663's floor, as in T1731 and its pooled forecast.
* Manuscript statistic: mean `z^2` over its pages.
* Null: 10,000 permutations of the form labels within each twin, `random.Random(1736)` per manuscript.
  The 99th percentile is the 9,900th smallest. A manuscript **passes** when its mean `z^2` is strictly
  above it (slack 1e-9). p = (1 + permutations at or above) / 10,001.

## Planted copies

As T1731: each page draws one lean from a normal distribution with mean 0 and SD .6 log-odds, used for
all its twins. Within each twin the labels are redealt by Fisher's noncentral hypergeometric with the
twin's total kept.

## Gates, in order

1. **Counts**: twins, token counts and cells with their `V`, per manuscript. No `O` or `E`.
2. **Forecast**, from counts alone: 1,000 planted copies, `random.Random(17361)`. A manuscript
   **qualifies** if at least 970 exceed its null 99th percentile. If fewer than 5 qualify, stop:
   **undecided**, and no `z` is computed.
3. **Positive control**: the first qualifying manuscript in T1616's order, 20 planted copies,
   `random.Random(17362)`. At least 18 must exceed the null 99th percentile. Else **control-failed**,
   and no manuscript is scored.
4. **Score** the qualifying manuscripts.

There is no negative arm: the issue fixes one arm, and the permutation null is the unplanted case.

## Decision

Share of qualifying manuscripts that pass.

| Result | Verdict |
|---|---|
| fewer than 5 qualify | undecided |
| control misses | control-failed |
| at least half pass | supported |
| none passes | refuted |
| otherwise | mixed |

A hash mismatch, a twin list unlike T1731's, a bug, or a difference between two runs stops the task.
No bar changes after a value is seen.

## Reported, not deciding

* Each manuscript's mean `z^2` beside the Voynich's 3.54. Page sizes differ, and T1651 showed that such
  values do not compare as sizes of a lean.
* The same pages with T1731's strata (twin by fifth of the line), each against its own null.
* Herne: strata also split by scribe and work.
* Herne: machine readings against hand-made transcriptions. The score is made again on ground-truth
  pages only and on the other pages only, with the ground-truth share of twin tokens. A page counts as
  ground truth when all its regions are marked `GT`.

## What the statistic cannot tell apart

* A scribe's page lean from a transcription's. Most Herne pages are machine readings, which may drop
  abbreviation marks on a faint page. That would raise `z^2`.
* A page lean from a change of hand, exemplar or work, or from a habit that lasts only a few lines.
* The Herne expansions are not hand-checked.
* The CREMMA Latin manuscripts record no expansion, so Latin scribes are not tested.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

```
python3.14 -B -s scripts/t1736.py check
PYTHONHASHSEED=0 sh scripts/t1736_run.sh counts <dl> results/t1736 <scratch>
PYTHONHASHSEED=0 sh scripts/t1736_run.sh forecast <dl> results/t1736 <scratch>
PYTHONHASHSEED=0 sh scripts/t1736_run.sh control <dl> results/t1736 <scratch>
PYTHONHASHSEED=0 sh scripts/t1736_run.sh score <dl> results/t1736 <scratch>
```

Each step's output is committed before the next runs. All four are then made again under
`PYTHONHASHSEED=1` into `<scratch>` and compared with `cmp`. No value depends on set order.
