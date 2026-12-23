# T1663: with the word held fixed, does each page lean to one twin form?

**Verdict: supported.** In `IT2a`, pages differ in which form of a twin pair they use far more than a
random deal of the same labels does, within Currier language, twin and fifth of the line. The mean
squared page z is 3.54, where chance gives 1.00. None of 10,000 permutations reached it.

This is a lean of the page with the word held fixed. It does not by itself show a scribe's state
through a sitting: see the limits below.

![Mean squared page z per group against its null](score.svg)

## Deciding values (`IT2a`)

| Value | Result | Bar | Met |
|---|---:|---|---|
| Forecast: planted copies above the null 99th percentile | 1000 of 1000 | at least 970 | yes |
| Positive control: planted copies above the null 99th percentile | 20 of 20 | at least 18 | yes |
| p of the mean z² | .0001 (0 of 10,000) | < .01 supported, > .05 refuted | supported |

| Mean z² of | Value |
|---|---:|
| Manuscript, 311 page x pair cells on 148 pages | 3.544 |
| Permutation null: median, 99th percentile, largest | 0.998, 1.192, 1.312 |
| Forecast copies: lowest, median, highest | 1.805, 2.257, 2.827 |
| Positive control copies: lowest, highest | 2.001, 2.464 |

The manuscript is above every copy with a ±.4 log-odds lean, so its page leans are larger than the
planted ones.

## Per pair and per Currier language (not deciding)

p comes from the same permutations. Every p in this table and the `GC2a` column is .0001.

| Group | `IT2a` cells | `IT2a` mean z² | `IT2a` null 99th | `GC2a` mean z² |
|---|---:|---:|---:|---:|
| all | 311 | 3.54 | 1.19 | 3.57 |
| ch / sh | 132 | 2.42 | 1.31 | 2.56 |
| o / qo | 89 | 5.48 | 1.38 | 5.25 |
| t / k | 90 | 3.28 | 1.39 | 3.34 |
| Currier A | 88 | 1.84 | 1.37 | 1.77 |
| Currier B | 223 | 4.22 | 1.23 | 4.33 |

`GC2a` (exploratory) has 321 cells. It passed both gates too (1000 of 1000 and 20 of 20).

## Section and hand also held (added in the plan, not deciding)

The rule holds only Currier language. Here the strata are also split by section and hand.

| Group | `IT2a` cells | `IT2a` mean z² | `IT2a` p | `GC2a` mean z² | `GC2a` p |
|---|---:|---:|---:|---:|---:|
| all | 233 | 2.85 | .0001 | 2.94 | .0001 |
| ch / sh | 116 | 2.02 | .0001 | 2.17 | .0001 |
| o / qo | 59 | 4.33 | .0001 | 4.47 | .0001 |
| t / k | 58 | 3.00 | .0001 | 2.78 | .0001 |
| Currier A | 73 | 1.56 | .001 | 1.67 | .0004 |
| Currier B | 160 | 3.44 | .0001 | 3.48 | .0001 |

The statistic is lower and stays far from chance. The cells differ from the deciding ones, since finer
strata leave fewer with `V` of 2 or more. So the drop is not a clean measure of what section and hand
explain.

## The ch/sh lean against T1632's vowel (not deciding)

Spearman correlation across pages of the ch/sh z with the page's vowel deviation, recomputed from
`GC2a` under T1632's rules.

| ch/sh z from | Pages | z against e share minus stratum's | \|z\| against distance from stratum mix |
|---|---:|---:|---:|
| `IT2a` | 126 | +.12 | -.22 |
| `GC2a` | 129 | +.08 | -.24 |

A page's ch/sh lean says little about its vowel after ch/sh. No significance was computed. The
negative second column may come from page size; that was not tested.

## Limits

* **A lean with the word fixed can still come from vocabulary, through the neighbors.** If the choice
  between twins depends on the word before or after, a page's vocabulary moves its twin shares. The
  null does not hold the neighbors.
* A word repeated in one form within a few lines raises z². The test cannot tell that from a state
  lasting a page.
* Paragraph-first lines are not held apart.
* 4,450 of the 9,642 `IT2a` mid-line twin tokens belong to two pairs. The null permutes each pair on
  its own, so its spread for the pooled value may be too narrow. The per-pair values do not share
  tokens, and each is above the largest of its 10,000 permutations.

## Where the task or the plan was wrong

* The plan, and the issue, say a page lean among twins cannot come from vocabulary. That is too
  strong, for the reason in the first limit. Under the fixed rule the verdict is supported either
  way. The issue's further reading, that a fixed rule of the script would give no page lean, was not
  tested against rules that look at neighboring words.
* The positive control draws from the same generator as the forecast, as the plan says. It checks the
  code on new draws and adds little else.
* The branch is based on `runs/i1210-t1607`, not `origin/main` as the issue says, on the
  coordinator's instruction.

## Exposure

The author recounted T1632 (T1649) before this task and so knew its per-page vowel values. The
deciding statistic does not use them.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` an empty folder. Python
3.14, `nice -n 10`, at most 2 processes, except the self-test and the graph.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `python3.14 -B -s scripts/t1663.py check` (self-test) | | 0 |
| `bash scripts/t1663_phase.sh cells DL` | 2dd251e9 | 0, 0 |
| `bash scripts/t1663_phase.sh forecast DL` | 885744c9 | 0, 0 |
| `bash scripts/t1663_phase.sh control DL` | 94ad693c | 0, 0 |
| `bash scripts/t1663_phase.sh score DL` | abe25fc4 | 0, 0 |
| `bash scripts/t1663_repeat.sh DL <scratch>` | this one | 0 |
| `python3.14 -B -s scripts/t1663_graph.py` | this one | 0 |

The repeat made all 8 JSON files again under each of `PYTHONHASHSEED` 0 to 4: 40 runs, all exit 0,
all byte-identical to the committed files. No value has a spread over hash seeds.

## Files

* `plan.md`: the rule, committed before any value it judges.
* `cells_*.json`: tokens and `V` per page and pair, committed before any `O - E`.
* `forecast_*.json`, `control_*.json`: the two gates.
* `score_*.json`: every group, the z of every cell, the null histogram and the two extra readings.
* `score.svg`: the graph.
