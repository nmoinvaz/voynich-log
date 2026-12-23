# T1688: does the run-length page lean survive with the neighboring glyphs held fixed?

**Verdict: supported.** In `ZL3b`, with the previous word's last glyph and the next word's first glyph
held fixed, pages still lean to the longer or the shorter `e` and `i` run with the word held fixed. The
mean squared page z is 3.78 with the keys, against 4.58 without them on the same tokens. None of
10,000 permutations reached either. The excess with the keys is 77.7% of the excess without, and
the plan's bar was one half.

The keys cost about what finer strata cost a lean that owes the neighbors nothing: the calibration
(a plant that ignores the neighbors) gave a ratio of .805. So the neighbors carry little of the lean.
The lean is shown for Currier B. In Currier A (11 cells in `ZL3b`) it is weak either way.

## Deciding values (`ZL3b`)

| Value | Result | Bar | Met |
|---|---:|---|---|
| Forecast: planted copies above the keyed null 99th percentile (1.278) | 1000 of 1000 | at least 970 | yes |
| Positive control: planted copies above it | 20 of 20 | at least 18 | yes |
| `x`, excess with the keys (mean z² − 1), 143 cells | 2.780 | | |
| `x0`, excess without the keys, same tokens and cells | 3.576 | > 0 | yes |
| `p0`, without the keys | .0001 (0 of 10,000) | at most .05 | yes |
| `p`, with the keys | .0001 (0 of 10,000) | < .01 supported, > .05 refuted | supported |
| `x / x0` | .777 | at least .5 supported, under .25 refuted | supported |

The unplanted null arm, not deciding, had 0 of 20 copies above the 99th percentile (largest 1.230).

## Everything pooled, `ZL3b` and `IT2a` (`IT2a` is exploratory)

| Value | `ZL3b` | `IT2a` |
|---|---:|---:|
| Cells, both keys | 143 | 129 |
| `V` summed, with keys / without | 704.4 / 871.8 | 684.0 / 834.6 |
| Mean z², with keys | 3.780 | 4.093 |
| Mean z², without keys | 4.576 | 4.994 |
| Keyed null: median, 99th percentile, largest | 0.995, 1.278, 1.533 | 0.993, 1.302, 1.531 |
| `x / x0` | .777 | .774 |
| `x / x0`, previous glyph only | .937 | .937 |
| `x / x0`, next glyph only | .918 | .865 |
| Forecast copies: lowest, median | 1.842, 2.521 | 1.874, 2.668 |
| Control copies: lowest, highest | 2.231, 3.006 | 2.368, 3.057 |
| Null arm: highest | 1.230 | 1.171 |
| Calibration ratio (plant that ignores neighbors), q05 to q95 | .805, .712 to .904 | .815, .730 to .912 |
| Neighbors alone (no-key statistic on redeals within keyed strata): mean, 99th percentile | 1.236, 1.560 | 1.214, 1.561 |

`IT2a` passed both gates too (1000 of 1000 and 20 of 20). Its pooled verdict under the same rule is
supported (p .0001, `x / x0` .774). It reads the same ink as `ZL3b`, so it does not replicate it.

The neighbors alone give a mean of 1.24 on redeals with no page lean, so about .24 of the 3.58 without
keys can come from the keyed margins. The observed excess with keys is far above any such redeal
(largest 1.76).

## `e` and `i` apart, by Currier language, and each key alone (not deciding)

`ZL3b`. p comes from the same permutations. "x / x0" is the excess with keys over the excess without.

| Group | Cells | Mean z² with keys | p | Mean z² without | p0 | x / x0 |
|---|---:|---:|---:|---:|---:|---:|
| all | 143 | 3.78 | .0001 | 4.58 | .0001 | .777 |
| `e` runs | 73 | 3.29 | .0001 | 3.66 | .0001 | .862 |
| `i` runs | 70 | 4.29 | .0001 | 5.53 | .0001 | .726 |
| Currier A | 11 | 1.59 | .081 | 2.13 | .018 | .517 |
| Currier B | 132 | 3.96 | .0001 | 4.78 | .0001 | .784 |
| `e`, A | 3 | 1.49 | .217 | 1.70 | .164 | .712 |
| `e`, B | 70 | 3.37 | .0001 | 3.74 | .0001 | .864 |
| `i`, A | 8 | 1.62 | .101 | 2.30 | .026 | .478 |
| `i`, B | 62 | 4.64 | .0001 | 5.95 | .0001 | .734 |
| previous glyph only, all (164 cells) | 164 | 4.18 | .0001 | 4.40 | .0001 | .937 |
| next glyph only, all (158 cells) | 158 | 4.22 | .0001 | 4.50 | .0001 | .918 |

Currier A has few cells and its null 99th percentile is far above 1 (2.1 with both keys), so the A
rows say little. `IT2a`'s rows, with the same layout, are in `score_IT2a.json`.

## T1679's statistic on `ZL3b` (not deciding)

With no keys and every mid-line twin token, as T1679 did, `ZL3b` gives a mean z² of 4.215 on 179
cells (null 99th percentile 1.258, p .0001). It is the first run-length score on `ZL3b`. `e` is 3.40
and `i` is 5.12. The same code gives `IT2a` 4.560 on 177 cells, which is T1679's value, under Python
3.10 where T1679 used 3.14.

## Choices the plan made where the issue was open

* **Twin list for `ZL3b`:** `IT2a`'s list from T1639, since both are read as written. `ZL3b`'s counts of
  the listed words differ a little from `IT2a`'s (all are at least 31). Recorded in `cells_ZL3b.json`.
* Neighbor classes from distinct word types per file and side (top 5 glyphs and `other`). For `ZL3b`:
  previous `y r n l s other`, next `o ch q sh d other`. `dropped` neighbors keep their place and go to
  `other`.
* Floor `V` ≥ 1 for a cell, the keyed `V` in the keyed design. Same tokens and cells for the no-key
  statistic, by T1669's rule.
* Added abstain rule: undecided if `x0` ≤ 0 or `p0` > .05. It did not fire.
* Python 3.10 and CRLF-as-LF hashing for repository files, since this checkout is Windows. Neither
  changes a value (checked on `IT2a` against T1679).

## What the plan got wrong

Nothing that changed a value. The plan did not say that no value depends on set order. The code
sorts every set it iterates, and the repeat below confirms it.

## Limits

* One glyph on each side does not hold the whole neighbor word, or words farther off. A lean that
  survives can still be page vocabulary acting through those.
* A transcriber's lean looks the same as a scribe's: run lengths are counted by eye. `ZL3b` and `IT2a`
  read the same ink.
* A lean that lasts a page cannot be told from one that lasts a few lines, or from section, hand or
  layout. This test holds only Currier language, twin, fifth and the neighbor classes.
* Cells with |z| above 2: 42 of 143 with keys, 52 without (counted after scoring).

## Commands

From the repository root. `DL` is `../../voynich-log/dl`, `<scratch>` an empty folder. Python 3.10,
standard library, one process, priority lowered inside the script.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `py -3.10 -B -s scripts/t1688.py check` (self-test) | | 0 |
| `bash scripts/t1688_phase.sh cells DL` | a3d9271e | 0, 0 |
| `bash scripts/t1688_phase.sh forecast DL` | 0cbff2bf | 0, 0 |
| `bash scripts/t1688_phase.sh control DL` | 156541c2 | 0, 0 |
| `bash scripts/t1688_phase.sh score DL` | 447f0263 | 0, 0 |
| `bash scripts/t1688_repeat.sh DL <scratch>` | this one | 0 |
| `py -3.10 -X utf8 -B -s scripts/t1688_report.py` (tables above) | | 0 |

Run times: cells 3 s, forecast 2 min, control 4 s, score 4 min 53 s. The plan is `48a60a42`, pushed before
any value it judges.

The repeat made all 12 JSON files of the four phases again under each of `PYTHONHASHSEED` 0 to 4: 40
runs, all exit 0, and all 60 `cmp` comparisons of the six kinds per file were byte-identical to the
committed files. No value has a spread over hash seeds. It took 31 min.

## Files

* `plan.md`: the rule, committed before any value it judges.
* `cells_*.json`: tokens, `V` per cell with and without keys, neighbor classes and type counts.
* `forecast_*.json`, `calibration_*.json`, `control_*.json`, `null_arm_*.json`: the gates, the
  calibration and the null arm.
* `score_*.json`: every group for both keys and each alone, the z of every cell, neighbors alone and
  T1679's statistic.
