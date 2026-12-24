# T1711: do the three twin pairs shift together from paragraph to paragraph?

**Verdict: control-failed.** The counts are too small to see a shared shift of the planted size. In
`IT2a`, 143 of 1,000 planted copies beat the null's 99th percentile at a shared shift of .4 log-odds,
against 970 needed. No correlation of the manuscript was computed. The result is neither for nor
against the hypothesis.

![Share of planted copies that beat the null, by planted shared shift](power.svg)

## Deciding values (`IT2a`)

| Value | Result | Bar | Met |
|---|---:|---|---|
| Forecast: planted copies above the null 99th percentile | 143 of 1,000 | at least 970 | **no** |
| Positive control | not run | at least 18 of 20 | |
| Unplanted arm | not run | none, reported | |
| p of the token-weighted mean r | not computed | < .01 supported, > .05 refuted | |

The forecast failed, so the run stopped there, as the plan says. `GC2a` also missed, at 143 of 1,000.

| Null and planted copies at .4 | `IT2a` | `GC2a` |
|---|---:|---:|
| Null: median mean r | -.000 | -.004 |
| Null: 99th percentile | .237 | .227 |
| Planted copies: median mean r | .112 | .114 |
| Planted copies above the 99th percentile, of 1,000 | 143 | 143 |

## The shared shift that would give 97%

Copies above the null 99th percentile, of 1,000. Each pair also keeps its own .6 spread.

| Planted shared shift | `IT2a` | `GC2a` |
|---:|---:|---:|
| .4 (the task's plant) | 143 | 143 |
| .5 | 250 | 297 |
| .6 | 449 | 480 |
| .7 | 640 | 681 |
| .8 | 822 | 857 |
| .9 | 926 | 936 |
| 1.0 | 965 | **977** |
| 1.2 | **997** | 996 |
| 1.4 | 999 | 999 |
| 1.6 | 1,000 | 1,000 |
| 2.0 | 1,000 | 1,000 |

`IT2a` needs 1.2 on this grid (the crossing lies between 1.0 and 1.2). `GC2a` needs 1.0. A shift of
.4 takes an even share of `sh` to 60%, and a shift of 1.2 takes it to 77%.

## Counts

| Count | `IT2a` | `GC2a` | `IT2a`, shared words kept | `GC2a`, shared words kept |
|---|---:|---:|---:|---:|
| Paragraphs | 772 | 775 | 772 | 775 |
| Paragraphs with a cell | 241 | 265 | 289 | 318 |
| Paragraphs with 2 or more pairs | 85 | 99 | 172 | 199 |
| Paragraphs with all 3 pairs | 13 | 19 | 71 | 79 |
| Pages holding the entered paragraphs | 33 | 32 | 45 | 42 |
| Cells: ch/sh | 142 | 180 | 149 | 187 |
| Cells: o/qo | 25 | 35 | 211 | 241 |
| Cells: t/k | 172 | 168 | 172 | 168 |
| Paragraphs with ch/sh and o/qo | 22 | 34 | 99 | 133 |
| Paragraphs with ch/sh and t/k | 76 | 84 | 81 | 89 |
| Paragraphs with o/qo and t/k | 13 | 19 | 134 | 135 |
| Currier A / B paragraphs | 0 / 85 | 1 / 98 | 4 / 168 | 6 / 193 |

The left two columns are the plan's. Counting a shared word once leaves o/qo with few cells, and ch/sh
with t/k carries 71% of the `IT2a` weight (2,272 of 3,179 tokens).

## The other reading (added after the forecast, not deciding)

The task asks for T1678's cells, which count a shared word in both pairs, and for T1680's pooling,
which counts it once. The plan chose once. Under the other reading the forecast at .4 also fails:

| Forecast at .4, shared words kept | `IT2a` | `GC2a` |
|---|---:|---:|
| Null: 99th percentile | .140 | .148 |
| Planted copies above it, of 1,000 | 331 | 314 |

So the verdict does not depend on the reading. A score under that reading would also lean to
"supported", because a shared token moves two z the same way.

## Where the task or the plan was wrong

* The task names both T1678's cells and T1680's pooling. They differ on shared words. See above.
* The plant of .4 cannot be seen with these counts. The issue's "refuted" branch was out of reach.
* The main script is `scripts/t1711.py`. That fits the issue's `scripts/t1711*.py` but not the
  `scripts/t1711_*` of the task message.

No step of the plan had to change.

## For a redesign

* No correlation of paragraph z across pairs has been computed, so a new bar can still be set blind.
  The counts and the power values are now seen.
* `results/t1678/score_*.json` hold a z per paragraph and pair (shared words kept). They were not read
  here.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` an empty folder. Python
3.14 standard library, `nice -n 10`, at most 2 processes.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `python3.14 -B -s scripts/t1711.py check` (self-test) | 340aeebf | 0 |
| `bash scripts/t1711_phase.sh counts DL` | c5b88698 | 0, 0 |
| `bash scripts/t1711_phase.sh forecast DL` | ceec2d2f | 0, 0 |
| `bash scripts/t1711_repeat.sh DL <scratch>` | this one | 0 |
| `bash scripts/t1711_kept.sh DL <scratch>` | this one | 0 |
| `python3.14 -B -s scripts/t1711_graph.py` | this one | 0 |

The repeat made the 4 JSON files of counts and forecast again under `PYTHONHASHSEED=1`, after a first
run under 0. All were byte-identical. The 2 `kept_*.json` files matched too, and so did a second draw
of `power.svg`. The graph imports the repository's `scripts/data_graphs.py` unchanged.

## Files

* `plan.md`: the rule, committed before any value it judges.
* `counts_*.json`: entered paragraphs, and tokens and V per cell.
* `forecast_*.json`: the power gate and the grid of larger shifts.
* `kept_*.json`: the forecast under the other reading.
* `power.svg`: the graph.
