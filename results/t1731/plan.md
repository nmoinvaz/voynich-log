# T1731 plan: do medieval scribes lean by page in their own variant spellings?

Issue #1337. A new test, not a recount. T1663 found that each Voynich page leans to one form of a twin
with the word held fixed (IT2a mean z squared 3.54 against 1.00). Here the twin is a word that a scribe
writes both abbreviated and in full. Only real manuscripts are counted. Nothing is decoded.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1616's report (abbreviation by line position) and T1663's (3.54).
* The structure of the three sources: tags, column names, rows and regions per Herne manuscript, a few
  Herne line pairs (written and expanded), and which sources record an expansion at all.
* Per manuscript totals from a dry run of the loader: pages, mid-line abbreviated words, and how many of
  those got an expansion. 60 frequent and 40 random spelling expansions from Herne.
* No twin, no twin count, no count of either form on any page, and no `z`.

## Data

`results/t1616/SHA256SUMS` (itself `f17049749323e0885bc0c8ed7a0543af8e96a8679481426d558fb756aa9f8f66`),
relative to `~/Source/voynich-log/dl`. The loader checks every line of it and stops on a mismatch.

| Reused script | SHA-256 |
|---|---|
| `scripts/t1616_load.py` | `af3251f0f4754e93714f0b47597dd0eba4ddc36b23d5ddb4bd7e5ddfadcc58db` |
| `scripts/t1616_marks.py` | `2e748b5486cefc0c1bed993af49afb431e1ab11ca524325e18234e080f425fb1` |
| `scripts/t1663.py` | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |

No IVTFF file is read. The Voynich's 3.54 is quoted from `results/t1663/score_IT2a.json`.

## Where the rule and the data pull apart

The rule's twin needs "the same expansion". T1616 never needed one.

| Source | Manuscripts | Expansion on record |
|---|---:|---|
| CREMMA-Medieval-LAT | 21 Latin | **none**: the transcription is graphematic |
| Faithful Transcriptions | 4 German | yes, per word (TEI `choice`, `expan`) |
| Herne | 13 Middle Dutch | partly, a column `expanded` in the rich spreadsheet |

* **Choice: the 21 Latin manuscripts get no twins and so cannot qualify.** No expansion is made up for
  them. The deciding result therefore says nothing about Latin scribes. Their page files are few (2 to
  17).
* The Herne rich spreadsheet lacks H4, H5 and most of H3. Its expanded text also joins hyphenated words
  and drops numerals and punctuation, so its words do not line up with the written ones.

## Units

`scripts/t1731_load.py` does all of this.

* Manuscripts: the 38 that T1616 loaded. T1616's order: CREMMA by folder name, D1 to D4, H1 to H13.
* Lines and words: T1616's, split by `t1616_marks.words`. The loader stops unless each manuscript has
  T1616's lines with T1616's word counts.
* Pages, as the files give them: a CREMMA ALTO file, a TEI `surface`, a Herne image (manuscript, image
  file and folio of `manuscript_data_metadata.xlsx`, the sheet T1616 read).
* A word is compared folded: casefolded (so long s is s), NFC, r rotunda as r.
* German: each line is read twice, as written and with each `choice` as its `expan`. A word that differs
  is abbreviated and the second reading is its expansion. A word that does not differ is full, unless it
  carries a T1616 mark other than a German vowel mark, when it is left out (abbreviated, no expansion).
  A line whose two readings have unequal word counts is left out whole.
* Herne: a word is abbreviated if T1616's list says so. Its expansion comes from one table for all Herne
  manuscripts, built from the rich spreadsheet: within each region the written words are matched in
  order to the expanded words (an abbreviated word matches a word that holds its plain letters in order,
  with the same first letter). A spelling enters the table if it was matched at least twice and 90% of
  the matches give one expansion. Every token of that spelling then has that expansion, so a page
  cannot lose tokens because its matching failed. **Choice**: all of this, including one table for all
  Herne rather than one per manuscript, which would drop H4 and H5 for a gap in the spreadsheet.
* Token: a mid-line word (not first or last) of a line with 4 or more words (**choice**, T1616's and
  T1663's floor).

## Twins and statistic

* Full form of a word `w`: unabbreviated tokens that read `w`. Abbreviated form: tokens whose expansion
  is `w`. **Choice**: all abbreviated spellings of `w` are one form.
* Twin: a word with at least 5 mid-line tokens of each form in the manuscript (**choice**: mid-line).
* A is the abbreviated form.
* Cell: a page and a twin, as the issue says. Stratum: twin x fifth of the line, `5 i // (n - 1)`, as in
  T1663.
* `z = (O - E) / sqrt(V)` with T1663's `O`, `E` and `V`, and a cell enters with `V` at least 2, T1663's
  floor. The statistic is the mean of `z^2` over a manuscript's cells. `t1663.build`, `redeal`,
  `statistics`, `quantile` and `judge` are used unchanged.
* Null: 10,000 permutations of the two labels within each stratum, `random.Random(1731)` per
  manuscript. The 99th percentile is the 9,900th smallest. A manuscript **passes** when its mean `z^2`
  is strictly above it (slack 1e-9). p = (1 + permutations at or above) / 10,001.

The floor `V >= 2` needs about 8 tokens of one word on one page, so only frequent words make cells.

## Planted copies

Each page draws one lean from a normal distribution with mean 0 and SD .6 (**choice**: normal), in
log-odds, used for all its twins. Within a stratum the labels are redealt with each token's odds
multiplied by `exp(lean)` and the stratum's total kept: Fisher's noncentral hypergeometric. It is drawn
as one binomial per page, redrawn until they add up, after a common odds factor that sets the expected
total right. The factor does not change the distribution.

## Gates, in order

1. **Counts**: the twin list, token counts and cells with their `V`, per manuscript. No `O` or `E`.
2. **Forecast**, from counts alone: 1,000 planted copies, `random.Random(17311)`. A manuscript
   **qualifies** if at least 970 exceed its null 99th percentile. One without cells does not. If fewer
   than 5 qualify, stop: **undecided**, and no `z` is computed.
3. **Positive control**: the first qualifying manuscript in T1616's order, 20 planted copies,
   `random.Random(17312)`. At least 18 must exceed the null 99th percentile. Else **control-failed**,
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

A hash mismatch, a bug, or a difference between two runs stops the task. No bar changes after a value
is seen.

## Reported, not deciding

* Each manuscript's mean `z^2`, by language, beside the Voynich's 3.54. Page sizes differ, and T1651
  showed that such values do not compare as sizes of a lean.
* The same statistic with one cell per page, all twins pooled, which is nearer T1663's cells.
* Herne: strata also split by scribe and work (the sheet's `scribe` and `content`).
* Herne: ground-truth pages only, and the share of twin tokens on them. A page counts as ground truth
  when all its regions are marked `GT`; the rest are machine readings.

## What the statistic cannot tell apart

* A scribe's page lean from a transcription's. Most Herne pages are machine readings, which may drop
  abbreviation marks on a faint page. The German transcriptions are crowd work, and different people may
  have taken different pages. Both would raise `z^2`.
* A page lean from a change of hand, exemplar or work, or from a habit that lasts only a few lines.
* The Herne expansions are not hand-checked.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

```
python3.14 -B -s scripts/t1731.py check
PYTHONHASHSEED=0 python3.14 -B -s scripts/t1731.py counts <dl> results/t1731
PYTHONHASHSEED=0 sh scripts/t1731_parts.sh forecast <dl> results/t1731 <scratch>
PYTHONHASHSEED=0 python3.14 -B -s scripts/t1731.py control <dl> results/t1731
PYTHONHASHSEED=0 sh scripts/t1731_parts.sh score <dl> results/t1731 <scratch>
```

Each of counts, forecast, control and score is committed before the next runs. All four are then made
again under `PYTHONHASHSEED=1` into `<scratch>` and compared with `cmp`.
