# T1705: do run lengths lean apart between the paragraphs of a page?

**Verdict: control-failed.** The power forecast missed its bar. A plant of ±.6 log-odds per paragraph
cleared the `IT2a` null 99th percentile in 801 of 1,000 copies, where 970 were needed. No paragraph of
the manuscript was scored. A plant of ±.75 would pass (973 of 1,000).

This says nothing for or against the hypothesis. It says that this design, on these counts, cannot be
trusted to see a lean of the planned size.

![Planted copies above the null 99th percentile by plant size](power.svg)

## Deciding values (`IT2a`)

| Value | Result | Bar | Met |
|---|---:|---|---|
| Forecast: planted copies above the null 99th percentile | 801 of 1,000 | at least 970 | **no** |
| Positive control: planted copies above the null 99th percentile | not run | at least 18 of 20 | |
| p of the mean z² | not computed | < .01 supported, > .05 refuted | |

The positive control and the unplanted null arm were not run. The plan stops a file at a failed
forecast.

## The forecast

| Value | `IT2a` (deciding) | `GC2a` (exploratory) |
|---|---:|---:|
| Planted ±.6 copies above the null 99th, of 1,000 | 801 | 818 |
| Null: median mean z² | 0.997 | 0.998 |
| Null: 99th percentile | 1.229 | 1.197 |
| Null: largest | 1.383 | 1.343 |
| Planted copies: lowest | 1.004 | 0.990 |
| Planted copies: median | 1.337 | 1.294 |
| Planted copies: highest | 1.836 | 1.644 |

## The plant that would pass

Sought after the failure, as the plan set out. Same null, same plant seed, 1,000 copies each.

| Plant per paragraph | `IT2a` above the 99th | `GC2a` above the 99th |
|---:|---:|---:|
| ±.60 | 801 | 818 |
| ±.65 | 890 | 904 |
| ±.70 | 950 | 958 |
| ±.75 | 973 | 983 |

## Counts

| Count | `IT2a` | `GC2a` | T1678 `IT2a` (glyph pairs) |
|---|---:|---:|---:|
| Paragraph x class cells | 213 | 280 | 532 |
| Pages holding them | 47 | 51 | 62 |
| Paragraphs holding them | 186 | 232 | 289 |
| Twin tokens in cells | 2,705 | 3,041 | 6,940 |
| Twin tokens in strata | 5,987 | 6,458 | 14,092 |

`IT2a` has 141 `e` cells and 72 `i` cells, 207 in Currier B and 6 in Currier A, 39 in a page's first
paragraph and 174 in later ones.

The run-length twins have less than half of T1678's tokens in strata, and well under half its cells.
That is the likely reason the same ±.6 plant passed there (996 of 1,000) and fails here.

## What is left open

* Whether run lengths differ between the paragraphs of a page. A lean of ±.6 or less is neither shown
  nor ruled out.
* No `O`, `E` or `z` of any paragraph was written or printed. A later test can still fix its bar
  blind to them. It has seen the cell counts and these power values.

## Where the task or the plan was wrong

* The issue says `origin/main`. The branch is based on `runs/i1281-t1678`, on the coordinator's
  instruction, so the T1639 twin list is a copy in this folder.
* The issue says "paragraph x twin cells". The plan read that as T1678's paragraph x pair, with the run
  class in the pair's place. The other reading, a cell per single word twin, was not run. It splits the
  same tokens into smaller cells, so fewer would reach `V` of .5.
* The plan's graph was the observed value against the null. There is no observed value, so the graph
  shows the power gate instead.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` an empty folder. Python
3.14, standard library, `nice -n 10`, one process.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `python3.14 -B -s scripts/t1705.py check` (self-test) | 99cd5423 | 0 |
| `bash scripts/t1705_phase.sh cells DL` | d04f0422 | 0, 0 |
| `bash scripts/t1705_phase.sh forecast DL` | 25ca94ae | 0, 0 |
| `bash scripts/t1705_phase.sh power DL` | 46ce2a94 | 0, 0 |
| `bash scripts/t1705_repeat.sh DL <scratch>` | this one | 0 |
| `python3.14 -B -s scripts/t1705_graph.py` | this one | 0 |

The `control` and `score` phases were not run. The repeat made the 6 JSON files again under
`PYTHONHASHSEED` 0 to 4, after a first run under 0. All 30 comparisons were byte-identical. See
[repeat.log](repeat.log).

## Files

* `plan.md`: the rule, committed before any value it judges.
* `cells_*.json`: tokens and V per paragraph and run class.
* `forecast_*.json`: the power gate.
* `power_*.json`: the plant sizes tried after the failure.
* `power.svg`: the graph, from `scripts/t1705_graph.py`.
* `t1639_pairs.md`: the twin lists, copied from `results/t1679/`.
* `repeat.log`: the repeat's exit codes and comparisons.
