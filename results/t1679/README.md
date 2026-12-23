# T1679: do the e-run and i-run lengths lean by page too?

**Verdict: supported.** In `IT2a`, pages differ in whether they write the longer or the shorter run of
a twin (`cheedy` or `chedy`, `daiin` or `dain`) far more than a random deal of the same labels does,
within Currier language, twin and fifth of the line. The mean squared page z is 4.56, where chance
gives 1.00. None of 10,000 permutations reached it.

The lean is shown for Currier B. In Currier A it is weak: p .024 alone, and .18 with section and hand
also held.

![Mean squared page z per group against its null](score.svg)

## Deciding values (`IT2a`)

| Value | Result | Bar | Met |
|---|---:|---|---|
| Forecast: planted copies above the null 99th percentile | 1000 of 1000 | at least 970 | yes |
| Positive control: planted copies above the null 99th percentile | 20 of 20 | at least 18 | yes |
| p of the mean z² | .0001 (0 of 10,000) | < .01 supported, > .05 refuted | supported |

The unplanted null arm, not deciding, had 0 of 20 copies above the 99th percentile.

| Mean z² of | Value |
|---|---:|
| Manuscript, 177 page x class cells on 109 pages | 4.560 |
| Permutation null: median, 99th percentile, largest | 0.997, 1.258, 1.477 |
| Forecast copies: lowest, median, highest | 2.230, 2.879, 3.618 |
| Positive control copies: lowest, highest | 2.298, 3.248 |
| Unplanted null arm: lowest, highest | 0.910, 1.158 |

The manuscript is above every copy with a ±.6 log-odds lean. 53 of the 177 cells have |z| above 2, so
the excess is not a few pages. That count was made after scoring.

## `e` and `i` apart, by Currier language (not deciding)

p comes from the same permutations.

| Group | `IT2a` cells | `IT2a` mean z² | `IT2a` null 99th | `IT2a` p | `GC2a` mean z² | `GC2a` p |
|---|---:|---:|---:|---:|---:|---:|
| all | 177 | 4.56 | 1.26 | .0001 | 4.46 | .0001 |
| `e` runs | 91 | 3.68 | 1.38 | .0001 | 3.53 | .0001 |
| `i` runs | 86 | 5.49 | 1.38 | .0001 | 5.40 | .0001 |
| Currier A | 37 | 1.51 | 1.61 | .024 | 1.53 | .019 |
| Currier B | 140 | 5.37 | 1.30 | .0001 | 5.25 | .0001 |
| `e`, A | 18 | 1.61 | 1.85 | .041 | 1.56 | .048 |
| `e`, B | 73 | 4.19 | 1.44 | .0001 | 4.05 | .0001 |
| `i`, A | 19 | 1.41 | 1.97 | .115 | 1.50 | .071 |
| `i`, B | 67 | 6.65 | 1.44 | .0001 | 6.49 | .0001 |

`GC2a` (exploratory) has 183 cells. It passed both gates too (1000 of 1000 and 20 of 20; null arm 0 of
20).

## Section and hand also held (added in the plan, not deciding)

| Group | `IT2a` cells | `IT2a` mean z² | `IT2a` p | `GC2a` mean z² | `GC2a` p |
|---|---:|---:|---:|---:|---:|
| all | 125 | 4.81 | .0001 | 4.58 | .0001 |
| `e` runs | 67 | 3.31 | .0001 | 3.31 | .0001 |
| `i` runs | 58 | 6.54 | .0001 | 5.93 | .0001 |
| Currier A | 23 | 1.26 | .180 | 1.11 | .322 |
| Currier B | 102 | 5.61 | .0001 | 5.34 | .0001 |

The lean stays with section and hand held. The cells differ from the deciding ones, since finer strata
leave fewer with `V` of 1 or more. So the change in mean z² does not measure what section and hand
explain.

## Against T1663's pooled page score (not deciding)

Spearman correlation across pages. "Mean z²" asks whether pages with a large run-length lean have a
large twin lean. "Signed" asks whether a page that leans to ch, o and t leans to the longer run.

| Run-length score | Pages | `IT2a` mean z² | `IT2a` signed | `GC2a` mean z² | `GC2a` signed |
|---|---|---:|---:|---:|---:|
| `e` and `i` | all | +.24 | +.36 | +.22 | +.38 |
| `e` and `i` | Currier A | +.27 | +.11 | +.13 | +.08 |
| `e` and `i` | Currier B | +.10 | +.40 | +.09 | +.43 |
| `e` | all | +.14 | +.25 | +.14 | +.26 |
| `i` | all | +.10 | +.42 | +.03 | +.39 |

Page counts are 104 (`IT2a`) and 106 (`GC2a`) for all pages. No significance was computed.

**These two scores are not independent.** In `IT2a`, 4,644 of the 5,987 run-length twin tokens are
also in a T1663 twin (`GC2a`: 4,728 of 6,458). One token of `cheedy` is a longer run in one test and a
ch in the other. That can push the signed correlation either way. Section and hand are not held in it
either. So the table does not show that one habit drives both leans.

## What this shows about the hypothesis

The run lengths lean by page, so a page lean is not confined to the three glyph choices. Whether it is
the same state as the ch/sh, o/qo and t/k lean is not shown.

## Limits

* **A transcriber's lean looks the same.** Run lengths are stroke counts read by eye, and a faint or
  crowded page may be read short or long. `IT2a` and `GC2a` agree, but both read the same ink.
* The null holds the word, not its neighbors. A choice tied to the neighboring word would move with
  page vocabulary.
* A word repeated in one form within a few lines raises z². The test cannot tell that from a state
  lasting a page.
* Paragraph-first lines are not held apart.

## Where the task or the plan was wrong

* The plan did not say that the run-length and T1663 page scores share tokens. The correlations are
  reported as planned, with that limit. The verdict does not use them. Within this test, `e` and `i`
  share no token.
* `aiiin`/`aiin`, one of T1639's twins, is left out, because `aiin` is also the longer side of
  `aiin`/`ain`. The plan fixed this before any page value.
* The branch is based on `runs/i1266-t1663`, not `origin/main` as the issue says, on the
  coordinator's instruction.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` an empty folder. Python 3.14,
`nice -n 10` and at most 2 processes for the phases.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `python3.14 -B -s scripts/t1679.py check` (self-test) | | 0 |
| `bash scripts/t1679_phase.sh cells DL` | b1f7d608 | 0, 0 |
| `bash scripts/t1679_phase.sh forecast DL` | b1f7d608 | 0, 0 |
| `bash scripts/t1679_phase.sh control DL` | 9634d12b | 0, 0 |
| `bash scripts/t1679_phase.sh score DL` | 923545ff | 0, 0 |
| `bash scripts/t1679_repeat.sh DL <scratch>` | this one | 0 |
| `python3.14 -B -s scripts/t1679_overlap.py DL` | this one | 0 |
| `python3.14 -B -s scripts/t1679_graph.py` | this one | 0 |

The repeat made all 10 JSON files of the four phases again under each of `PYTHONHASHSEED` 0 to 4: 40
runs, all exit 0, all byte-identical to the committed files. No value has a spread over hash seeds.
`overlap.json` and `score.svg` were each made twice with the same bytes.

## Files

* `plan.md`: the rule, committed before any value it judges.
* `t1639_pairs.md`: T1639's twin list, copied from `runs/i1242-t1639`.
* `cells_*.json`: tokens and `V` per page and class, committed before any `O - E`.
* `forecast_*.json`, `control_*.json`, `null_arm_*.json`: the gates and the null arm.
* `score_*.json`: every group, the z of every cell, the null histogram and the extra readings.
* `overlap.json`: tokens shared with T1663's twins.
* `score.svg`: the graph.
