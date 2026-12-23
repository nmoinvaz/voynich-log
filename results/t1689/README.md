# T1689: does the run-length lean run on from one page to the next?

Issue #1292. **Verdict: control-failed** (`IT2a`, deciding). The power forecast, made from counts alone,
missed its bar: a planted lean that runs on gave p below .01 in 878 of 1,000 copies, and 970 were
needed. No correlation of the manuscript was computed. Whether the run-length lean runs on across a
page turn is still open.

## Deciding values

| Value | Bar | `IT2a` | `GC2a` (exploratory) |
|---|---|---:|---:|
| Forecast: planted copies with p < .01 | at least 970 of 1,000 | 878, **failed** | 895, **failed** |
| Positive control: planted copies with p < .01 | at least 18 of 20 | not run | not run |
| Manuscript: one-sided p | < .01 supported, > .05 refuted | not computed | not computed |

The plan stops at a failed forecast, so the positive control, the unplanted null arm, the page scores
and the score were not run or written.

## Pages and pairs

| Value | `IT2a` | `GC2a` |
|---|---:|---:|
| Scored pages (summed V at least 4) | 56 | 61 |
| Consecutive pairs | 44 | 46 |
| Same leaf | 22 | 24 |
| Facing | 20 | 20 |
| Other consecutive | 2 | 2 |
| Pairs at least 3 pages apart | 366 | 369 |

Every `IT2a` pair is Currier B. `GC2a` has one Currier A pair. So a scored result would have spoken
for B only.

## Other readings of the forecast (not deciding)

Planted copies with p below .01. None reaches the 970 asked of the deciding reading.

| Reading | Copies | `IT2a` | `GC2a` |
|---|---:|---:|---:|
| Deciding: noise SD .6 | 1,000 | 878 | 895 |
| The lean itself at SD .6 (noise SD .43) | 1,000 | 837 | 846 |
| Noise SD .6, no floor on cells | 1,000 | 894 | 909 |
| Pages lean, nothing runs on (should be near 1%) | 200 | 1 | 2 |

The last row had p below .05 in 9 (`IT2a`) and 7 (`GC2a`) of 200 copies, near the 10 expected. So the
test does not call a lean that does not run on. It only lacks power.

In `IT2a` the planted difference of correlations ran from .006 to 1.087, with median .556. With 44
consecutive pairs, its spread is wide.

## What this means for a next task

T1674 asked the same of the glyph-pair lean and also missed its forecast (937 of 1,000, with a smaller
planted noise of SD .4). Both sets hold few scored pages per quire. A test across page turns needs
more scored pairs, or a statistic that draws more from each pair. A lower floor on summed V would add
pages, but noisier ones. None of this was tried here.

## The plan and the issue

* Nothing in the plan was found wrong. Its two open choices on the forecast, which SD the .6 is and
  whether cells keep T1679's floor, do not change the verdict.
* The branch is based on `runs/i1282-t1679`, not `origin/main` as the issue says, on the coordinator's
  instruction.
* No graph was made. The run stopped before any value of the manuscript.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` an empty folder. Python 3.14,
`nice -n 10`, at most 2 processes.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `python3.14 -B -s scripts/t1689.py check` (self-test) | | 0 |
| `bash scripts/t1689_phase.sh cells DL` | f03efd31 | 0, 0 |
| `bash scripts/t1689_phase.sh forecast DL` | 9572b5c3 | 0, 0 |
| `bash scripts/t1689_repeat.sh DL <scratch>` | this one | 0 |

The repeat made both JSON files of each transcription again under each of `PYTHONHASHSEED` 0 to 4: 20
runs, all exit 0, all byte-identical to the committed files. No value has a spread over hash seeds.

## Files

* `plan.md`: the rule, committed before any value it judges.
* `cells_*.json`: scored pages with tokens and `V`, and the pair lists, for each reading. No `O - E`.
* `forecast_*.json`: the forecast and the other readings.
